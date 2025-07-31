"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { MapPin, Clock, Globe } from "lucide-react"
import type { Place } from "../types/place"

interface PlacesListProps {
  places: Place[]
  selectedPlace: Place | null
  onSelectPlace: (place: Place) => void
}

export function PlacesList({ places, selectedPlace, onSelectPlace }: PlacesListProps) {
  if (places.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Search Results</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-muted-foreground text-center py-8">No places found. Try searching for a location.</p>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Found Places ({places.length})</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3 max-h-96 overflow-y-auto">
        {places.map((place, index) => (
          <div
            key={`${place.place_id}-${index}`}
            className={`p-3 rounded-lg border cursor-pointer transition-colors ${
              selectedPlace?.place_id === place.place_id ? "bg-primary/10 border-primary" : "hover:bg-muted"
            }`}
            onClick={() => onSelectPlace(place)}
          >
            <div className="space-y-2">
              <div className="flex items-start justify-between">
                <h3 className="font-medium text-sm">{place.name || "Unknown Place"}</h3>
                {place.category && (
                  <Badge variant="secondary" className="text-xs">
                    {place.category}
                  </Badge>
                )}
              </div>

              {place.formatted && <p className="text-xs text-muted-foreground">{place.formatted}</p>}

              <div className="flex items-center gap-4 text-xs text-muted-foreground">
                <div className="flex items-center gap-1">
                  <MapPin className="h-3 w-3" />
                  {place.lat.toFixed(4)}, {place.lon.toFixed(4)}
                </div>

                {place.country && (
                  <div className="flex items-center gap-1">
                    <Globe className="h-3 w-3" />
                    {place.country}
                  </div>
                )}

                {place.timezone && (
                  <div className="flex items-center gap-1">
                    <Clock className="h-3 w-3" />
                    {place.timezone.abbreviation_STD}
                  </div>
                )}
              </div>
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  )
}
