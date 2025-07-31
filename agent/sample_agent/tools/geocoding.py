"""
Geoapify Geocoding Tool for LangGraph Travel Agent

This module provides asynchronous geocoding functionality using the Geoapify Geocoding API.
It's designed to be used as a LangChain tool within a LangGraph-based AI agent for travel planning.

Key Features:
- Batch geocoding for multiple location queries
- Comprehensive location data extraction
- Type-safe data structures with TypedDict
- Async/await support for non-blocking operations
- Error handling for API failures
- Integration with LangChain tool ecosystem

Dependencies:
- httpx: Async HTTP client for API requests
- langchain: For @tool decorator and integration
- python-dotenv: Environment variable management
- typing: Type hints and data structures

Environment Variables Required:
- GEOAPIFY_API_KEY: Your Geoapify API key (get from https://geoapify.com)

Usage Example:
    from sample_agent.tools.geocoding import search_for_places
    import json
    
    # Search for multiple places (note the parameter structure)
    results = await search_for_places.ainvoke({"queries": ["Paris", "Tokyo", "New York"]})
    
    # Pretty print results
    print(json.dumps(results, indent=2))
    
    # Access place data
    for place in results:
        print(f"{place['name']} - {place['formatted']}")
        print(f"Coordinates: {place['lat']}, {place['lon']}")

Author: Raghu Nandan
Created for: LangGraph Travel Agent Project
"""

import os
import json
import asyncio
import httpx
from dotenv import load_dotenv
from typing import cast, List, Optional, TypedDict, Dict, Any

from langchain_core.runnables import RunnableConfig
from langchain_core.messages import AIMessage, ToolMessage
from langchain.tools import tool


# =============================================================================
# Type Definitions for Geoapify API Response Structure
# =============================================================================

class BBox(TypedDict):
    """
    Bounding box coordinates for a geographic area.
    
    Attributes:
        lon1 (float): Western longitude boundary
        lat1 (float): Southern latitude boundary  
        lon2 (float): Eastern longitude boundary
        lat2 (float): Northern latitude boundary
    """
    lon1: float
    lat1: float
    lon2: float
    lat2: float


class Rank(TypedDict):
    """
    Ranking information for search result relevance.
    
    Attributes:
        importance (float): Overall importance score (0.0 to 1.0)
        confidence (float): Confidence in the geocoding result (0.0 to 1.0)
        popularity (Optional[float]): Place popularity score
        match_type (Optional[str]): Type of match found ('exact', 'fuzzy', etc.)
    """
    importance: float
    confidence: float
    popularity: Optional[float]
    match_type: Optional[str]


class DataSource(TypedDict):
    """
    Information about the data source for the geocoded result.
    
    Attributes:
        sourcename (str): Name of the data source (e.g., 'openstreetmap')
        attribution (str): Required attribution text
        license (str): License information
        url (Optional[str]): URL to the data source
    """
    sourcename: str
    attribution: str
    license: str
    url: Optional[str]


class TimeZone(TypedDict):
    """
    Timezone information for the geocoded location.
    
    Attributes:
        name (str): IANA timezone name (e.g., 'America/New_York')
        offset_STD (str): Standard time offset (e.g., '-05:00')
        offset_STD_seconds (int): Standard time offset in seconds
        offset_DST (str): Daylight saving time offset (e.g., '-04:00')
        offset_DST_seconds (int): DST offset in seconds
        abbreviation_STD (str): Standard time abbreviation (e.g., 'EST')
        abbreviation_DST (str): DST abbreviation (e.g., 'EDT')
    """
    name: str
    offset_STD: str
    offset_STD_seconds: int
    offset_DST: str
    offset_DST_seconds: int
    abbreviation_STD: str
    abbreviation_DST: str


class Place(TypedDict):
    """
    Complete place information from Geoapify Geocoding API.
    
    This TypedDict represents a comprehensive geographic location with all
    available metadata from the Geoapify service. It includes administrative
    divisions, coordinates, timezone info, and data source attribution.
    
    Attributes:
        place_id (str): Unique identifier for the place
        name (Optional[str]): Place name (POI name, landmark, etc.)
        country (Optional[str]): Country name
        country_code (Optional[str]): ISO 3166-1 alpha-2 country code
        state (Optional[str]): State/province name
        state_code (Optional[str]): State code (e.g., 'CA' for California)
        county (Optional[str]): County name
        state_district (Optional[str]): State district
        city (Optional[str]): City name
        postcode (Optional[str]): Postal code
        district (Optional[str]): District within city
        suburb (Optional[str]): Suburb name
        retail (Optional[str]): Retail area name
        street (Optional[str]): Street name
        iso3166_2 (Optional[str]): ISO 3166-2 subdivision code
        lon (float): Longitude coordinate (-180 to 180)
        lat (float): Latitude coordinate (-90 to 90)
        result_type (Optional[str]): Type of result ('amenity', 'building', etc.)
        timezone (TimeZone): Timezone information
        formatted (Optional[str]): Human-readable formatted address
        address_line1 (Optional[str]): First line of address
        address_line2 (Optional[str]): Second line of address
        category (Optional[str]): Place category classification
        plus_code (Optional[str]): Plus code (Open Location Code)
        plus_code_short (Optional[str]): Short plus code
        rank (Optional[Rank]): Ranking and confidence information
        datasource (Optional[DataSource]): Data source attribution
        bbox (Optional[BBox]): Bounding box for the area
    
    Example:
        {
            "place_id": "51a4d3f4-b6d2-4d3a-9d4f-1234567890ab",
            "name": "Eiffel Tower",
            "city": "Paris",
            "country": "France",
            "lat": 48.8584,
            "lon": 2.2945,
            "formatted": "Eiffel Tower, Paris, France",
            "timezone": {"name": "Europe/Paris", ...}
        }
    """
    place_id: str
    name: Optional[str]
    country: Optional[str]
    country_code: Optional[str]
    state: Optional[str]
    state_code: Optional[str]
    county: Optional[str]
    state_district: Optional[str]
    city: Optional[str]
    postcode: Optional[str]
    district: Optional[str]
    suburb: Optional[str]
    retail: Optional[str]
    street: Optional[str]
    iso3166_2: Optional[str]
    lon: float
    lat: float
    result_type: Optional[str]
    timezone: TimeZone
    formatted: Optional[str]
    address_line1: Optional[str]
    address_line2: Optional[str]
    category: Optional[str]
    plus_code: Optional[str]
    plus_code_short: Optional[str]
    rank: Optional[Rank]
    datasource: Optional[DataSource]
    bbox: Optional[BBox]


# =============================================================================
# Environment Setup
# =============================================================================

# Load environment variables from .env file
load_dotenv()

# Get Geoapify API key from environment
GEOAPIFY_API_KEY = os.getenv("GEOAPIFY_API_KEY")

if not GEOAPIFY_API_KEY:
    raise ValueError(
        "GEOAPIFY_API_KEY environment variable is required. "
        "Get your API key from https://geoapify.com and add it to your .env file."
    )


# =============================================================================
# Main Geocoding Tool
# =============================================================================

@tool
async def search_for_places(queries: List[str]) -> List[Dict[str, Any]]:
    """
    Search for places using the Geoapify Geocoding API.
    
    This tool performs batch geocoding for multiple location queries, returning
    comprehensive place information including coordinates, administrative divisions,
    timezone data, and metadata. It's designed for use in travel planning applications
    where detailed location information is needed.
    
    The tool handles multiple queries concurrently and aggregates results from all
    searches. Each query can return up to 5 results, and the tool continues processing
    even if individual queries fail.
    
    Args:
        queries (List[str]): List of location queries to geocode.
                           Examples: ["Paris, France", "Tokyo Station", "Central Park NYC"]
                           
    Returns:
        List[Dict[str, Any]]: List of place dictionaries containing geocoded results.
                             Each dictionary follows the Place TypedDict structure.
                             Returns empty list if no results found.
    
    API Rate Limits:
        - Geoapify Free: 3000 requests/day
        - Consider implementing caching for production use
    
    Error Handling:
        - Individual query failures are logged but don't stop processing
        - Network errors are caught and logged
        - Invalid API responses are handled gracefully
        - Missing API key raises ValueError on import
    
    Example Usage:
        >>> # Single location search
        >>> results = await search_for_places.ainvoke({"queries": ["Charminar, Hyderabad"]})
        >>> print(f"Found {len(results)} places")
        >>> 
        >>> # Multiple location search
        >>> queries = ["Eiffel Tower", "Times Square", "Sydney Opera House"]
        >>> places = await search_for_places.ainvoke({"queries": queries})
        >>> 
        >>> # Pretty print results
        >>> print(json.dumps(places, indent=2))
        >>> 
        >>> for place in places:
        ...     print(f"{place['name']} in {place['city']}, {place['country']}")
        ...     print(f"Coordinates: ({place['lat']}, {place['lon']})")
    
    Integration with LangGraph:
        This tool integrates seamlessly with LangGraph workflows:
        
        ```python
        # In your LangGraph node
        async def chat_node(state: TravelAgentState, config: RunnableConfig):
            model_with_tools = model.bind_tools([search_for_places])
            response = await model_with_tools.ainvoke([
                SystemMessage(content="Find places for the user"),
                *state["messages"]
            ], config)
        ```
    
    Note:
        - Requires valid GEOAPIFY_API_KEY in environment
        - Uses async/await for non-blocking I/O operations
        - Results are returned as dictionaries (not Place objects) for JSON serialization
        - Timezone information may be None for some locations
    """
    found_places: List[Place] = []
    
    # Create async HTTP client for concurrent requests
    async with httpx.AsyncClient(timeout=30.0) as client:
        
        # Process each query individually
        for i, query in enumerate(queries):
            try:
                # Prepare API request parameters
                params = {
                    "text": query,
                    "lang": "en",                    # Response language
                    "limit": 5,                      # Max results per query
                    "format": "json",                # Response format
                    "apiKey": GEOAPIFY_API_KEY,     # API authentication
                }
                
                print(f"Geocoding query {i+1}/{len(queries)}: '{query}'")
                
                # Make API request
                response = await client.get(
                    "https://api.geoapify.com/v1/geocode/search", 
                    params=params
                )
                response.raise_for_status()  # Raise exception for HTTP errors
                
                # Parse JSON response
                api_results = response.json().get("results", [])
                print(f"Found {len(api_results)} results for '{query}'")

                # Transform API results to our Place schema
                for result in api_results:
                    place: Place = {
                        "place_id": result.get("place_id", ""),
                        "name": result.get("name"),
                        "country": result.get("country"),
                        "country_code": result.get("country_code"),
                        "state": result.get("state"),
                        "state_code": result.get("state_code"),
                        "county": result.get("county"),
                        "state_district": result.get("state_district"),
                        "city": result.get("city"),
                        "postcode": result.get("postcode"),
                        "district": result.get("district"),
                        "suburb": result.get("suburb"),
                        "retail": result.get("retail"),
                        "street": result.get("street"),
                        "iso3166_2": result.get("iso3166_2"),
                        "lon": float(result.get("lon", 0.0)),
                        "lat": float(result.get("lat", 0.0)),
                        "result_type": result.get("result_type"),
                        "formatted": result.get("formatted"),
                        "address_line1": result.get("address_line1"),
                        "address_line2": result.get("address_line2"),
                        "category": result.get("category"),
                        "timezone": result.get("timezone", {}),
                        "plus_code": result.get("plus_code"),
                        "plus_code_short": result.get("plus_code_short"),
                        "rank": result.get("rank"),
                        "datasource": result.get("datasource"),
                        "bbox": result.get("bbox"),
                    }
                    found_places.append(place)

            except httpx.HTTPStatusError as e:
                print(f"HTTP error for query '{query}': {e.response.status_code} - {e.response.text}")
            except httpx.RequestError as e:
                print(f"Network error for query '{query}': {e}")
            except Exception as e:
                print(f"Unexpected error querying '{query}': {e}")
    
    print(f"Total places found across all queries: {len(found_places)}")
    
    # Convert TypedDict objects to regular dicts for JSON serialization
    return [dict(place) for place in found_places]

if __name__ == "__main__":
    async def main():
        result = await search_for_places.ainvoke({"queries": ["Charminar"]})
        print(json.dumps(result, indent=2))  # Better print format
        print(type(search_for_places))      # Should show <class 'langchain_core.tools.tool.FunctionTool'>

    asyncio.run(main())
