"""
Reverse Geocoding Tool using Geoapify

This LangChain tool allows converting latitude/longitude coordinates into human-readable addresses
by querying Geoapify's Reverse Geocoding API.

Supported output includes:
    - Full formatted address
    - Address components (city, state, postcode, etc.)
    - Result filtering by location type (e.g., city, postcode)
    - Optional parameters for language, limit, and format

Environment:
    Requires GEOAPIFY_API_KEY to be set in your environment or .env file.
"""

import os
from typing import Optional
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_core.tools import tool
import httpx

# Load environment variables from `.env`
load_dotenv()
GEOAPIFY_API_KEY = os.getenv("GEOAPIFY_API_KEY")


class ReverseGeocodeRequest(BaseModel):
    
    lat: float = Field(..., description="Latitude coordinate of the location.")
    lon: float = Field(..., description="Longitude coordinate of the location.")
    type: Optional[str] = Field(None, description="Optional type filter: country, state, city, postcode, etc.")
    lang: Optional[str] = Field("en", description="Language for the result. Default is 'en'.")
    limit: Optional[int] = Field(1, description="Maximum number of results to return.")
    format: Optional[str] = Field("json", description="Response format. Default is 'json'.")


@tool()
def reverse_geocode(input: ReverseGeocodeRequest) -> dict:
    """
Geoapify Reverse Geocoding Tool for LangChain Agents

This LangChain-compatible tool performs **reverse geocoding** using the Geoapify API, 
translating geographic coordinates (latitude and longitude) into human-readable addresses.

Key Features:
-------------
- Converts (lat, lon) into a full postal address or specific location components.
- Supports filtering results by feature type (e.g., `city`, `postcode`, `state`, etc.).
- Accepts language, result limit, and response format as configurable parameters.
- Useful for location tagging, geospatial data processing, and map-based applications.

Input Schema:
-------------
Expects a `ReverseGeocodeRequest` object with the following fields:
- `lat` (float): Latitude coordinate.
- `lon` (float): Longitude coordinate.
- `type` (Optional[str]): Filter results by location type (`country`, `city`, etc.).
- `lang` (Optional[str], default: `'en'`): Language code for the address result.
- `limit` (Optional[int], default: 1): Maximum number of results.
- `format` (Optional[str], default: `'json'`): Response format (`json`, `geojson`, or `xml`).

Returns:
--------
A `dict` with reverse geocoding results or an error message. On success, the result includes:
- `formatted`: The full human-readable address.
- `address_line1`, `city`, `state`, `postcode`, etc.
- `lat`, `lon`: Confirmed coordinates.
- `result_type`, `rank`, and `datasource`.

Environment:
------------
Requires the `GEOAPIFY_API_KEY` to be defined in your `.env` or shell environment.

Example:
--------
```python
input_data = ReverseGeocodeRequest(
    lat=52.52,
    lon=13.405,
    type="city",
    lang="en",
    limit=3
)
result = reverse_geocode.invoke({"input": input_data.model_dump()})
"""
    if not GEOAPIFY_API_KEY:
        return {"error": "Geoapify API key not found in environment variables."}

    base_url = "https://api.geoapify.com/v1/geocode/reverse"

    params = {
        "lat": input.lat,
        "lon": input.lon,
        "format": input.format,
        "apiKey": GEOAPIFY_API_KEY,
        "lang": input.lang,
        "limit": input.limit
    }

    if input.type:
        params["type"] = input.type

    try:
        response = httpx.get(base_url, params=params)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError as e:
        return {"error": f"HTTP error: {str(e)}"}
    except Exception as e:
        return {"error": f"Request failed: {str(e)}"}


# Example usage for testing
if __name__ == "__main__":
    input_data = ReverseGeocodeRequest(
        lat=52.47944744483806,
        lon=13.213967739855434,
        format="json",
        type="city",
        limit=5,
        lang="en"
    )
    result = reverse_geocode.invoke({"input":input_data.model_dump()})
    print(result)
