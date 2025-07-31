import os
import sys
import json
import asyncio
from typing import Dict, List, Any

# --- Step 1: Import and Configure Loguru for Rich Logging ---
from loguru import logger
os.environ["LANGCHAIN_TRACING_V2"] = "false"
# LangGraph and LangChain imports
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import SystemMessage, ToolMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, END, START
from langgraph.checkpoint.memory import MemorySaver

# CopilotKit imports for state streaming to the frontend
from copilotkit import CopilotKitState
from copilotkit.langgraph import copilotkit_customize_config, copilotkit_exit

# LLM import
from langchain_google_genai import ChatGoogleGenerativeAI



# Import ALL Tools
from sample_agent.tools.geocoding import search_for_places
from sample_agent.tools.reverse_geocoding import reverse_geocode
from sample_agent.tools.routing import Route_bw_2_waypoints
from sample_agent.tools.points_of_interest import get_places

logger.remove()
# --- THE FIX 1: Change logging level to DEBUG ---
logger.add(
    sys.stderr,
    level="DEBUG", # Changed from INFO to DEBUG
    format="<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    colorize=True
)

# --- Environment Variables ---
from dotenv import load_dotenv
load_dotenv()

GEOAPIFY_API_KEY = os.getenv("GEOAPIFY_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
logger.info("Environment variables loaded.")

# --- Tool Registration ---
tools = [search_for_places, reverse_geocode, Route_bw_2_waypoints,get_places]
logger.info(f"Registered {len(tools)} tools: {[t.name for t in tools]}")

# --- Agent State Definition ---
class TravelAgentState(CopilotKitState):
    """Fully autonomous travel agent state."""
    places: List[Dict[str, Any]] = []
    selected_places: List[Dict[str, Any]] = []
    routes: List[Dict[str, Any]] = []
    pois: List[Dict[str, Any]] = []
    itinerary: str = ""

def clean_message_history(messages):
    """
    Clean the message history to ensure proper ordering for Mistral API.
    """
    # (Your clean_message_history function remains the same)
    cleaned_messages = []
    for i, message in enumerate(messages):
        if isinstance(message, AIMessage):
            has_tool_messages_after = False
            for j in range(i + 1, len(messages)):
                if isinstance(messages[j], ToolMessage):
                    has_tool_messages_after = True
                    break
                elif not isinstance(messages[j], ToolMessage):
                    break
            if message.tool_calls or not has_tool_messages_after or i == len(messages) - 1:
                cleaned_messages.append(message)
        else:
            cleaned_messages.append(message)
    return cleaned_messages

# --- Graph Nodes ---
@logger.catch
async def start_flow(state: TravelAgentState, config: RunnableConfig):
    """Entry point of the agent flow."""
    thread_id = config.get("configurable", {}).get("thread_id")
    logger.success(f"[{thread_id}] --- Starting New Autonomous Agent Flow ---")
    return state

@logger.catch
async def chat_and_execute_tools_node(state: TravelAgentState, config: RunnableConfig):
    """
    This single node is the agent's core loop. It reasons, calls tools,
    and accumulates state until the task is complete.
    """
    thread_id = config.get("configurable", {}).get("thread_id")
    logger.info(f"[{thread_id}] Entering agent core loop...")
    
    system_prompt = """
    You are a fully autonomous expert travel agent. Your goal is to create a complete trip plan in a single, continuous process.

    You MUST follow this exact sequence of steps:
    1.  **Search for Places:** When the user gives you a start (A) and end (B) location, your FIRST action is to use the `search_for_places` tool to get their coordinates.
    2.  **Calculate Route:** Once you have the coordinates from the `search_for_places` tool, your SECOND action is to use the `Route_bw_2_waypoints` tool. You must extract the `lat` and `lon` values and format them into strings with no spaces, like `['lat,lon', 'lat,lon']`.
    3.  **Find POIs:** After you have calculated a route, and ONLY if the user mentioned interests (like "museums", "restaurants", "sights","accomodations","parks","hotels"), your THIRD action is to use the `get_places` tool.
        - For the `route_geometry` parameter, you MUST use the `geometry` data from the output of the `Route_bw_2_waypoints` tool.
        - For the `categories` parameter, use appropriate Geoapify terms like 'tourism.attraction', 'catering.restaurant', 'entertainment.museum'.
    4.  **Generate Itinerary:** After all tools have been called and you have the route and POI data, your FINAL task is to generate a comprehensive, human-readable summary of the trip. **DO NOT** call any more tools at this stage. Just provide the final text summary.
    """
    model = ChatGoogleGenerativeAI(model="gemini-2.5-flash",api_key=GOOGLE_API_KEY)
    
    config = copilotkit_customize_config(config, emit_intermediate_state=[
        {"state_key": "places", "tool": "search_for_places"},
        {"state_key": "routes", "tool": "Route_bw_2_waypoints"},
        {"state_key": "pois", "tool": "get_places"},
        {"state_key": "itinerary"}
    ])
    
    model_with_tools = model.bind_tools([*state.get("copilotkit", {}).get("actions", []), *tools])
    cleaned_messages = clean_message_history(state["messages"])
    logger.info(f"[{thread_id}] Invoking LLM with {len(cleaned_messages)} cleaned messages...")
    
    try:
        response = await model_with_tools.ainvoke([SystemMessage(content=system_prompt)] + cleaned_messages, config)
    except Exception as e:
        logger.error(f"[{thread_id}] Error invoking LLM: {e}")
        recent_messages = cleaned_messages[-3:] if len(cleaned_messages) > 3 else cleaned_messages
        logger.info(f"[{thread_id}] Retrying with {len(recent_messages)} recent messages...")
        response = await model_with_tools.ainvoke([SystemMessage(content=system_prompt)] + recent_messages, config)
    
    if not response.tool_calls:
        logger.success(f"[{thread_id}] Task complete. LLM generated final itinerary.")
        await copilotkit_exit(config)
        state["itinerary"] = response.content
        state["messages"].append(response)
        return state
    
    logger.info(f"[{thread_id}] LLM decided to call tools: {[tc['name'] for tc in response.tool_calls]}")
    tool_messages = []
    
    for tool_call in response.tool_calls:
        tool_to_call = next((t for t in tools if t.name == tool_call['name']), None)
        if not tool_to_call:
            logger.error(f"[{thread_id}] Invalid tool requested: {tool_call['name']}")
            continue
        
        logger.info(f"[{thread_id}] Executing tool: '{tool_call['name']}'...")
        tool_output = await tool_to_call.ainvoke(tool_call['args'])
        logger.success(f"[{thread_id}] Tool '{tool_call['name']}' executed.")

        # --- THE FIX 2: Add a debug log to inspect the tool's raw output ---
        logger.debug(f"[{thread_id}] Raw output from '{tool_call['name']}':\n{json.dumps(tool_output, indent=2)}")
        
        if tool_call['name'] == 'search_for_places':
            state['places'] = tool_output
        elif tool_call['name'] == 'Route_bw_2_waypoints':
            state['routes'] = [tool_output] if isinstance(tool_output, dict) else tool_output
        elif tool_call['name'] == 'get_places':
            state['pois'] = tool_output
        
        tool_messages.append(ToolMessage(content=json.dumps(tool_output, indent=2), tool_call_id=tool_call['id']))
    
    state["messages"].append(response)
    state["messages"].extend(tool_messages)
    
    return state

# --- Reconstructed Graph ---
# (Your graph definition remains the same)
workflow = StateGraph(TravelAgentState)
workflow.add_node("start_flow", start_flow)
workflow.add_node("agent_core_loop", chat_and_execute_tools_node)
workflow.set_entry_point("start_flow")
workflow.add_edge(START, "start_flow")
workflow.add_edge("start_flow", "agent_core_loop")

def should_continue(state: TravelAgentState):
    if not state["messages"]:
        return "agent_core_loop"
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and not last_message.tool_calls:
        logger.success("Condition met: No tool calls in last message. Ending graph.")
        return END
    else:
        logger.info("Condition met: Looping back to agent core for next step.")
        return "agent_core_loop"

workflow.add_conditional_edges("agent_core_loop", should_continue)
checkpointer = MemorySaver()
graph = workflow.compile(checkpointer=checkpointer)
logger.info("Autonomous LangGraph workflow compiled successfully.")

if __name__ == "__main__":
    thread_id = "autonomous-trip-1"
    config = {"configurable": {"thread_id": thread_id}}
    
    async def run_simulation():
        logger.info(f"--- Simulating Autonomous Agent Run for thread_id: {thread_id} ---")
        initial_prompt = "I want to walk from Times Square to Central Park in New York City?"
        initial_state = {"messages": [HumanMessage(content=initial_prompt)]}
        
        final_state = {}
        async for event in graph.astream(initial_state, config=config, stream_mode="values"):
            logger.info("--- Agent Step Complete ---")
            final_state = event
        
        logger.success("--- Agent Run Complete ---")
        logger.info("Final Itinerary:")
        print(final_state.get('itinerary', "No itinerary generated."))
    
    asyncio.run(run_simulation())