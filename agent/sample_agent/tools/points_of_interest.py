import os
from dotenv import load_dotenv
import httpx
import asyncio
from typing import Optional
from pydantic import BaseModel, Field
from langchain.tools import tool

load_dotenv()
GEOAPIFY_BASE_URL = "https://api.geoapify.com/v2/places"
GEOAPIFY_API_KEY = os.getenv("GEOAPIFY_API_KEY")

class PlacesAPIParams(BaseModel):
    categories: Optional[str] = Field(default=None, description="Comma-separated list of place categories (e.g. 'catering.restaurant,catering.cafe').")
    conditions: Optional[str] = Field(default=None, description="Optional place conditions (e.g. 'internet_access.free').")
    filter: str = Field(..., description="Filter places by location: circle:<lon>,<lat>,<radiusMeters> OR rect:<lon1>,<lat1>,<lon2>,<lat2> OR geometry:<geometryId> OR place:<placeId>.")
    bias: Optional[str] = Field(default=None, description="Bias location using proximity:<lon>,<lat> to prioritize closer places.")
    limit: Optional[int] = Field(default=10, description="Max number of results to return.")
    offset: Optional[int] = Field(default=0, description="Result offset for pagination.")
    lang: Optional[str] = Field(default="en", description="2-character language code (ISO 639-1).")
    name: Optional[str] = Field(default=None, description="Filter results by place name.")
    
@tool()
async def get_places(params: PlacesAPIParams) -> dict:
    """
    Queries the Geoapify Places API to discover and retrieve detailed information about points of interest (POIs) within a specified geographic area.

    This tool is essential for agents that need to find locations based on type and proximity, such as restaurants, museums, hotels, or tourist attractions. It allows for complex spatial filtering (searching within a circle or rectangle) and can prioritize results based on proximity to a given point.

    Args:
        params (PlacesAPIParams): A Pydantic model containing the query parameters. The LLM must construct an object matching this schema.
            - categories (Optional[str]): A comma-separated string of hierarchical categories to search for. Use general categories for broad searches (e.g., 'accommodation') or specific ones for narrow searches (e.g., 'accommodation.hotel').
              Key Examples:
              - Accommodation: 'accommodation', 'accommodation.hotel', 'accommodation.hostel'
              - Commercial: 'commercial.shopping_mall', 'commercial.supermarket'
              - Catering: 'catering.restaurant', 'catering.cafe', 'catering.bar'
              - Entertainment: 'entertainment.museum', 'entertainment.cinema', 'entertainment.theme_park'
              - Leisure: 'leisure.park', 'leisure.spa', 'leisure.playground'
              - Tourism: 'tourism.attraction', 'tourism.sights', 'tourism.information'
              - Sport: 'sport.fitness_centre', 'sport.stadium'
            - conditions (Optional[str]): A comma-separated string of conditions to filter by.
              Example: "internet_access.free,wheelchair.yes,dogs"
            - filter (str): **REQUIRED**. The geographic area to search within. Must be one of the following formats:
              - Circle: "circle:<lon>,<lat>,<radius_in_meters>"
                Example: "circle:13.3777,52.5163,5000" (search within 5km of Brandenburg Gate)
              - Rectangle: "rect:<lon1>,<lat1>,<lon2>,<lat2>"
                Example: "rect:13.0,52.0,13.8,52.8"
            - bias (Optional[str]): Prioritizes results closer to a given point. Format: "proximity:<lon>,<lat>"
              Example: "proximity:13.3777,52.5163" (results will be sorted by distance from this point)
            - limit (Optional[int]): The maximum number of places to return. Default is 10.
            - lang (Optional[str]): The two-letter language code for the results. Default is 'en'.

    Returns:
        dict: The raw JSON response from the Geoapify Places API, structured as a GeoJSON FeatureCollection.
              - On success, contains a "features" key with a list of place objects.
              - On failure, returns a dictionary with an "error" key.

    Example Usage (LangChain Agent):
    An LLM, when given a prompt like "Find museums near the Brandenburg Gate", should generate a tool call like this:
    ```json
    {
      "tool_calls": [
        {
          "name": "get_places",
          "args": {
            "params": {
              "categories": "entertainment.museum",
              "filter": "circle:13.3777,52.5163,2000",
              "bias": "proximity:13.3777,52.5163",
              "limit": 5
            }
          }
        }
      ]
    }
    ```
    """
    if not GEOAPIFY_API_KEY:
        return {"error": "Geoapify API key not found in environment variables."}
    query_params = {
        "categories": params.categories,
        "conditions": params.conditions,
        "filter": params.filter,
        "bias": params.bias,
        "limit": params.limit,
        "offset": params.offset,
        "lang": params.lang,
        "name": params.name,
        "apiKey":GEOAPIFY_API_KEY,
    }

    # Remove keys with None values
    query_params = {k: v for k, v in query_params.items() if v is not None}

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(GEOAPIFY_BASE_URL, params=query_params)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            return {"error": f"HTTP Error: {str(e)}"}
        except Exception as e:
            return {"error": f"Unexpected error: {str(e)}"}


if __name__=="__main__":
    params = PlacesAPIParams(
        categories="catering.restaurant,catering.cafe",
        filter="circle:11.575382,48.137107,1000",  # Munich center
        bias="proximity:11.575382,48.137107",
        limit=5,
        lang="en",
    )
    
    async def main():
        # Correctly structure the input dictionary
        input_data = {"params": params.model_dump()}
        
        # Use ainvoke for async tools
        result = await get_places.ainvoke(input_data)
        print(result)

    asyncio.run(main())