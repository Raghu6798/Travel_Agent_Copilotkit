"use client"

import { useState } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { MapPin, Star, Globe, CheckCircle } from "lucide-react"
import type { Place } from "../types/place"

interface PlaceSelectionInterruptProps {
  places: Place[]
  query: string
  message: string
  onSelection: (selectedPlaces: Place[]) => void
}

export function PlaceSelectionInterrupt({ places, query, message, onSelection }: PlaceSelectionInterruptProps) {
  const [selectedPlaces, setSelectedPlaces] = useState<Place[]>([])

  const togglePlaceSelection = (place: Place) => {
    setSelectedPlaces((prev) => {
      const isSelected = prev.some((p) => p.place_id === place.place_id)
      if (isSelected) {
        return prev.filter((p) => p.place_id !== place.place_id)
      } else {
        return [...prev, place]
      }
    })
  }

  const handleConfirmSelection = () => {
    // If no places selected, select all
    const finalSelection = selectedPlaces.length > 0 ? selectedPlaces : places
    onSelection(finalSelection)
  }

  const selectAll = () => {
    setSelectedPlaces(places)
  }

  const clearAll = () => {
    setSelectedPlaces([])
  }

  return (
    <Card className="w-full max-w-3xl mx-auto mb-4 border-2 border-blue-200 bg-blue-50/50">
      <CardHeader className="bg-blue-100/50">
        <CardTitle className="flex items-center gap-2 text-blue-900">
          <MapPin className="h-5 w-5" />
          Human-in-the-Loop: Place Selection
        </CardTitle>
        <div className="space-y-2">
          <p className="text-sm text-blue-800 font-medium">Query: "{query}"</p>
          <p className="text-sm text-blue-700">{message}</p>
        </div>
      </CardHeader>
      <CardContent className="space-y-4 pt-4">
        <div className="flex items-center justify-between">
          <p className="text-sm text-muted-foreground">
            Found {places.length} places. Select the ones you're interested in:
          </p>
          <div className="flex gap-2">
            <Button variant="outline" size="sm" onClick={selectAll}>
              Select All
            </Button>
            <Button variant="outline" size="sm" onClick={clearAll}>
              Clear All
            </Button>
          </div>
        </div>

        <div className="grid gap-3 max-h-96 overflow-y-auto">
          {places.map((place, index) => {
            const isSelected = selectedPlaces.some((p) => p.place_id === place.place_id)
            return (
              <div
                key={`${place.place_id}-${index}`}
                className={`p-4 rounded-lg border cursor-pointer transition-all ${
                  isSelected
                    ? "bg-green-50 border-green-300 ring-2 ring-green-200"
                    : "bg-white hover:bg-gray-50 border-gray-200"
                }`}
                onClick={() => togglePlaceSelection(place)}
              >
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-2">
                      <h3 className="font-medium text-base">{place.name || "Unknown Place"}</h3>
                      {place.category && (
                        <Badge variant="secondary" className="text-xs">
                          {place.category}
                        </Badge>
                      )}
                      {isSelected && <CheckCircle className="h-4 w-4 text-green-600" />}
                    </div>

                    {place.formatted && <p className="text-sm text-muted-foreground mb-2">{place.formatted}</p>}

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

                      {place.rank && (
                        <div className="flex items-center gap-1">
                          <Star className="h-3 w-3" />
                          {(place.rank.importance * 100).toFixed(0)}% relevance
                        </div>
                      )}
                    </div>
                  </div>

                  <div
                    className={`w-5 h-5 rounded-full border-2 flex items-center justify-center ${
                      isSelected ? "bg-green-500 border-green-500" : "border-gray-300 hover:border-gray-400"
                    }`}
                  >
                    {isSelected && <div className="w-2 h-2 bg-white rounded-full" />}
                  </div>
                </div>
              </div>
            )
          })}
        </div>

        <div className="flex items-center justify-between pt-4 border-t bg-white rounded-lg p-3">
          <p className="text-sm text-muted-foreground">
            {selectedPlaces.length > 0
              ? `${selectedPlaces.length} place${selectedPlaces.length > 1 ? "s" : ""} selected`
              : "No places selected (will include all results)"}
          </p>

          <Button
            onClick={handleConfirmSelection}
            className="bg-gradient-to-r from-blue-500 to-green-600 hover:from-blue-600 hover:to-green-700"
          >
            ✅ Confirm Selection
          </Button>
        </div>
      </CardContent>
    </Card>
  )
}
