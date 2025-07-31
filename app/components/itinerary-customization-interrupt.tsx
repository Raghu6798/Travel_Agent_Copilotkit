"use client"

import { useState } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Calendar, Clock, MapPin, Plus, X } from "lucide-react"

interface ItineraryItem {
  day: number
  activity: string
  location: string
  duration: string
  priority: "high" | "medium" | "low"
  status: "included" | "excluded"
}

interface ItineraryCustomizationInterruptProps {
  itinerary: ItineraryItem[]
  onCustomization: (customizedItinerary: ItineraryItem[]) => void
}

export function ItineraryCustomizationInterrupt({ itinerary, onCustomization }: ItineraryCustomizationInterruptProps) {
  const [localItinerary, setLocalItinerary] = useState<ItineraryItem[]>(
    itinerary.map((item) => ({ ...item, status: "included" })),
  )
  const [newActivity, setNewActivity] = useState({
    day: 1,
    activity: "",
    location: "",
    duration: "2 hours",
    priority: "medium" as const,
  })

  const toggleActivityStatus = (index: number) => {
    setLocalItinerary((prev) =>
      prev.map((item, i) =>
        i === index ? { ...item, status: item.status === "included" ? "excluded" : "included" } : item,
      ),
    )
  }

  const addNewActivity = () => {
    if (newActivity.activity.trim() && newActivity.location.trim()) {
      setLocalItinerary((prev) => [
        ...prev,
        {
          ...newActivity,
          status: "included",
        },
      ])
      setNewActivity({
        day: 1,
        activity: "",
        location: "",
        duration: "2 hours",
        priority: "medium",
      })
    }
  }

  const removeActivity = (index: number) => {
    setLocalItinerary((prev) => prev.filter((_, i) => i !== index))
  }

  const handleConfirmItinerary = () => {
    onCustomization(localItinerary)
  }

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case "high":
        return "bg-red-100 text-red-800"
      case "medium":
        return "bg-yellow-100 text-yellow-800"
      case "low":
        return "bg-green-100 text-green-800"
      default:
        return "bg-gray-100 text-gray-800"
    }
  }

  const groupedByDay = localItinerary.reduce(
    (acc, item) => {
      if (!acc[item.day]) acc[item.day] = []
      acc[item.day].push(item)
      return acc
    },
    {} as Record<number, ItineraryItem[]>,
  )

  return (
    <Card className="w-full max-w-4xl mx-auto mb-4">
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Calendar className="h-5 w-5" />
          Customize Your Travel Itinerary
        </CardTitle>
        <p className="text-sm text-muted-foreground">
          Review and customize your itinerary. You can include/exclude activities, add new ones, or modify existing
          plans.
        </p>
      </CardHeader>
      <CardContent className="space-y-6">
        {/* Itinerary by Days */}
        <div className="max-h-96 overflow-y-auto space-y-4">
          {Object.entries(groupedByDay)
            .sort(([a], [b]) => Number.parseInt(a) - Number.parseInt(b))
            .map(([day, activities]) => (
              <div key={day} className="border rounded-lg p-4">
                <h3 className="font-semibold mb-3 flex items-center gap-2">
                  <Calendar className="h-4 w-4" />
                  Day {day}
                </h3>
                <div className="space-y-2">
                  {activities.map((item, index) => {
                    const globalIndex = localItinerary.findIndex(
                      (i) => i.day === item.day && i.activity === item.activity && i.location === item.location,
                    )
                    return (
                      <div
                        key={`${item.day}-${index}`}
                        className={`p-3 rounded border transition-all ${
                          item.status === "included"
                            ? "bg-white border-gray-200"
                            : "bg-gray-50 border-gray-300 opacity-60"
                        }`}
                      >
                        <div className="flex items-start justify-between">
                          <div className="flex-1">
                            <div className="flex items-center gap-2 mb-1">
                              <h4 className={`font-medium text-sm ${item.status === "excluded" ? "line-through" : ""}`}>
                                {item.activity}
                              </h4>
                              <Badge className={getPriorityColor(item.priority)}>{item.priority}</Badge>
                            </div>
                            <div className="flex items-center gap-4 text-xs text-muted-foreground">
                              <div className="flex items-center gap-1">
                                <MapPin className="h-3 w-3" />
                                {item.location}
                              </div>
                              <div className="flex items-center gap-1">
                                <Clock className="h-3 w-3" />
                                {item.duration}
                              </div>
                            </div>
                          </div>

                          <div className="flex items-center gap-2">
                            <button
                              onClick={() => toggleActivityStatus(globalIndex)}
                              className={`w-4 h-4 rounded border-2 flex items-center justify-center ${
                                item.status === "included" ? "bg-primary border-primary" : "border-gray-300"
                              }`}
                            >
                              {item.status === "included" && <div className="w-2 h-2 bg-white rounded-full" />}
                            </button>
                            <Button
                              variant="ghost"
                              size="sm"
                              onClick={() => removeActivity(globalIndex)}
                              className="h-6 w-6 p-0 text-red-500 hover:text-red-700"
                            >
                              <X className="h-3 w-3" />
                            </Button>
                          </div>
                        </div>
                      </div>
                    )
                  })}
                </div>
              </div>
            ))}
        </div>

        {/* Add New Activity */}
        <div className="border-t pt-4">
          <h4 className="font-medium mb-3 flex items-center gap-2">
            <Plus className="h-4 w-4" />
            Add New Activity
          </h4>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-3">
            <Input
              placeholder="Activity"
              value={newActivity.activity}
              onChange={(e) => setNewActivity((prev) => ({ ...prev, activity: e.target.value }))}
            />
            <Input
              placeholder="Location"
              value={newActivity.location}
              onChange={(e) => setNewActivity((prev) => ({ ...prev, location: e.target.value }))}
            />
            <Input
              placeholder="Duration"
              value={newActivity.duration}
              onChange={(e) => setNewActivity((prev) => ({ ...prev, duration: e.target.value }))}
            />
            <select
              className="px-3 py-2 border rounded-md text-sm"
              value={newActivity.day}
              onChange={(e) => setNewActivity((prev) => ({ ...prev, day: Number.parseInt(e.target.value) }))}
            >
              {Array.from({ length: Math.max(5, Math.max(...localItinerary.map((i) => i.day))) }, (_, i) => (
                <option key={i + 1} value={i + 1}>
                  Day {i + 1}
                </option>
              ))}
            </select>
          </div>
          <Button onClick={addNewActivity} size="sm" variant="outline">
            <Plus className="h-3 w-3 mr-1" />
            Add Activity
          </Button>
        </div>

        {/* Confirmation */}
        <div className="flex items-center justify-between pt-4 border-t">
          <p className="text-sm text-muted-foreground">
            {localItinerary.filter((i) => i.status === "included").length} activities included
          </p>

          <Button
            onClick={handleConfirmItinerary}
            className="bg-gradient-to-r from-green-500 to-blue-600 hover:from-green-600 hover:to-blue-700"
          >
            🎯 Confirm Itinerary
          </Button>
        </div>
      </CardContent>
    </Card>
  )
}
