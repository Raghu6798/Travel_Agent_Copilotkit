import os
from typing import List, Optional
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from loguru import logger
from langchain_core.tools import tool
import httpx

# Load environment variables
load_dotenv()
GEOAPIFY_API_KEY = os.getenv("GEOAPIFY_API_KEY")

# Define the input schema
class RouteAPIRequest(BaseModel):
    waypoints: List[str] = Field(..., description="List of lat,lon coordinates. Example: ['50.679023,4.569876', '50.66170,4.578667']")
    mode: str = Field("drive", description="Travel mode. E.g., drive, walk, bicycle, hike, etc.")
    details: Optional[str] = Field("instruction_details", description="Optional route details. E.g., instruction_details,route_details,elevation")
    format: Optional[str] = Field("json", description="Response format. Default is json.")
    type: Optional[str] = Field("balanced", description="Route optimization type. E.g., balanced, short, less_maneuvers")
    units: Optional[str] = Field("metric", description="Units of measurement. E.g., metric or imperial")
    lang: Optional[str] = Field("en", description="Language for instructions. E.g., en, es, fr")
    avoid: Optional[str] = Field(None, description="Avoid specific features. E.g., tolls|ferries|location:35.234045,-80.836392")
    traffic: Optional[str] = Field(None, description="Traffic model. E.g., free_flow, approximated")
    max_speed: Optional[int] = Field(None, description="Max speed in km/h")

# Define the tool function
@tool()
def Route_bw_2_waypoints(input: RouteAPIRequest) -> dict:
    """
Geoapify Routing Tool for LangChain Agents

This tool uses the Geoapify Routing API to compute routes between waypoints with customizable options 
such as travel mode, traffic models, route type, and more. It's LangChain-compatible and ideal for 
map agents, travel advisors, and logistics applications.

Key Features:
-------------
- Computes routes for cars, bicycles, walking, or hiking.
- Accepts multiple waypoints (minimum 2) in lat,lon format.
- Supports routing constraints (avoid tolls/ferries, traffic, max speed).
- Includes rich details like turn-by-turn instructions, elevation, and route metrics.
- Internationalized with support for language and unit preferences.

Input Schema:
-------------
Expects a `RouteAPIRequest` object with the following fields:
- `waypoints` (List[str]): Required list of `lat,lon` strings (e.g., `["50.679023,4.569876", "50.66170,4.578667"]`)
- `mode` (str, default: `'drive'`): Travel mode (`drive`, `walk`, `bicycle`, `hike`, etc.)
- `details` (Optional[str]): Route info types (`instruction_details`, `route_details`, `elevation`)
- `format` (Optional[str], default: `'json'`)
- `type` (Optional[str], default: `'balanced'`): Routing style (`short`, `less_maneuvers`, etc.)
- `units` (Optional[str], default: `'metric'`)
- `lang` (Optional[str], default: `'en'`)
- `avoid` (Optional[str]): Constraints (`tolls|ferries|location:lat,lon`)
- `traffic` (Optional[str]): Traffic profile (`free_flow`, `approximated`)
- `max_speed` (Optional[int]): Speed limit in km/h

Returns:
--------
A `dict` containing route geometry, distance, duration, and optional instructions or an error.

Environment:
------------
Requires `GEOAPIFY_API_KEY` to be available in the environment.

Example:
--------
```python
input_data = RouteAPIRequest(
    waypoints=["50.679023,4.569876", "50.66170,4.578667"],
    mode="drive",
    details="instruction_details,route_details",
    avoid="tolls|ferries"
)
result = Route_bw_2_waypoints.invoke({"input": input_data.model_dump()})
"""
    if not GEOAPIFY_API_KEY:
        return {"error": "Geoapify API key not found in environment variables."}

    # Construct the query string
    base_url = "https://api.geoapify.com/v1/routing"
    cleaned_waypoints = [wp.replace(" ", "") for wp in input.waypoints]
    logger.debug(f"Cleaned waypoints before API call: {cleaned_waypoints}")
    
    waypoints_str = "|".join(cleaned_waypoints)

    params = {
        "waypoints": waypoints_str,
        "mode": input.mode,
        "details": input.details,
        "format": input.format,
        "type": input.type,
        "units": input.units,
        "lang": input.lang,
        "apiKey": GEOAPIFY_API_KEY
    }

    # Add optional parameters
    if input.avoid:
        params["avoid"] = input.avoid
    if input.traffic:
        params["traffic"] = input.traffic
    if input.max_speed:
        params["max_speed"] = input.max_speed

    # Make the API call
    try:
        response = httpx.get(base_url, params=params)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError as e:
        return {"error": f"HTTP error: {str(e)}"}
    except Exception as e:
        return {"error": f"Request failed: {str(e)}"}


if __name__=="__main__":
    input_data = RouteAPIRequest(
    waypoints=["50.679023,4.569876", "50.66170,4.578667"],
    mode="drive",
    details="instruction_details,route_details",
    avoid="tolls|ferries",
    format="json"
)
    
    result = Route_bw_2_waypoints.invoke({"input": input_data.model_dump()})
    print(result)