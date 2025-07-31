export interface BBox {
  lon1: number
  lat1: number
  lon2: number
  lat2: number
}

export interface Rank {
  importance: number
  confidence: number
  popularity?: number
  match_type?: string
}

export interface DataSource {
  sourcename: string
  attribution: string
  license: string
  url?: string
}

export interface TimeZone {
  name: string
  offset_STD: string
  offset_STD_seconds: number
  offset_DST: string
  offset_DST_seconds: number
  abbreviation_STD: string
  abbreviation_DST: string
}

export interface Place {
  place_id: string
  name?: string
  country?: string
  country_code?: string
  state?: string
  state_code?: string
  county?: string
  state_district?: string
  city?: string
  postcode?: string
  district?: string
  suburb?: string
  retail?: string
  street?: string
  iso3166_2?: string
  lon: number
  lat: number
  result_type?: string
  timezone?: TimeZone
  formatted?: string
  address_line1?: string
  address_line2?: string
  category?: string
  plus_code?: string
  plus_code_short?: string
  rank?: Rank
  datasource?: DataSource
  bbox?: BBox
}
