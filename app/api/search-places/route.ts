import { type NextRequest, NextResponse } from "next/server"

export async function POST(request: NextRequest) {
  try {
    const { queries } = await request.json()

    if (!queries || !Array.isArray(queries)) {
      return NextResponse.json({ error: "Queries array is required" }, { status: 400 })
    }

    // In a real implementation, you would call your Python backend here
    // For now, we'll simulate the API call to Geoapify directly
    const GEOAPIFY_API_KEY = process.env.GEOAPIFY_API_KEY

    if (!GEOAPIFY_API_KEY) {
      return NextResponse.json({ error: "Geoapify API key not configured" }, { status: 500 })
    }

    const foundPlaces = []

    for (const query of queries) {
      const params = new URLSearchParams({
        text: query,
        lang: "en",
        limit: "5",
        format: "json",
        apiKey: GEOAPIFY_API_KEY,
      })

      try {
        const response = await fetch(`https://api.geoapify.com/v1/geocode/search?${params}`)

        if (!response.ok) {
          console.error(`Error querying '${query}': ${response.statusText}`)
          continue
        }

        const data = await response.json()
        const apiResults = data.results || []

        for (const result of apiResults) {
          const place = {
            place_id: result.place_id || `${result.lat}-${result.lon}`,
            name: result.name,
            country: result.country,
            country_code: result.country_code,
            state: result.state,
            state_code: result.state_code,
            county: result.county,
            state_district: result.state_district,
            city: result.city,
            postcode: result.postcode,
            district: result.district,
            suburb: result.suburb,
            retail: result.retail,
            street: result.street,
            iso3166_2: result.iso3166_2,
            lon: result.lon || 0.0,
            lat: result.lat || 0.0,
            result_type: result.result_type,
            formatted: result.formatted,
            address_line1: result.address_line1,
            address_line2: result.address_line2,
            category: result.category,
            timezone: result.timezone,
            plus_code: result.plus_code,
            plus_code_short: result.plus_code_short,
            rank: result.rank,
            datasource: result.datasource,
            bbox: result.bbox,
          }
          foundPlaces.push(place)
        }
      } catch (error) {
        console.error(`Error querying '${query}':`, error)
      }
    }

    return NextResponse.json(foundPlaces)
  } catch (error) {
    console.error("Error in search-places API:", error)
    return NextResponse.json({ error: "Internal server error" }, { status: 500 })
  }
}
