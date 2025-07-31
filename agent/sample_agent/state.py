from typing import List,Dict,Any,TypedDict,Optional
from copilotkit import CopilotKitState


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


class TravelAgentState(CopilotKitState):
    """Travel agent state with places and itinerary data"""
    places: List[Dict[str, Any]] = []
    selected_places: List[Dict[str, Any]] = []
    itinerary: List[Dict[str, Any]] = []
    travel_preferences: Dict[str, Any] = {}
    current_search_query: str = ""