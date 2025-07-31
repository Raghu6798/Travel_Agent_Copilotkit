"use client"

import { useState } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Textarea } from "@/components/ui/textarea"
import { Badge } from "@/components/ui/badge"
import { Navigation, Clock, MapPin, MessageSquare } from "lucide-react"

interface RouteConfirmationInterruptProps {
  routes: any[]
  routeSummary: {
    distance?: string | number
    time?: string | number
    mode?: string
  }
  message: string
  onConfirmation: (confirmed: boolean, feedback?: string) => void
}

export function RouteConfirmationInterrupt({
  routes,
  routeSummary,
  message,
  onConfirmation,
}: RouteConfirmationInterruptProps) {
  const [feedback, setFeedback] = useState("")
  const [showFeedback, setShowFeedback] = useState(false)

  const handleConfirm = () => {
    onConfirmation(true, feedback)
  }

  const handleReject = () => {
    onConfirmation(false, feedback)
  }

  const formatDistance = (distance: string | number | undefined) => {
    if (!distance) return "Unknown"
    const dist = typeof distance === "string" ? Number.parseFloat(distance) : distance
    return dist > 1000 ? `${(dist / 1000).toFixed(1)} km` : `${dist.toFixed(0)} m`
  }

  const formatTime = (time: string | number | undefined) => {
    if (!time) return "Unknown"
    const timeNum = typeof time === "string" ? Number.parseFloat(time) : time
    const hours = Math.floor(timeNum / 3600)
    const minutes = Math.floor((timeNum % 3600) / 60)

    if (hours > 0) {
      return `${hours}h ${minutes}m`
    }
    return `${minutes}m`
  }

  return (
    <Card className="w-full max-w-2xl mx-auto mb-4 border-2 border-orange-200 bg-orange-50/50">
      <CardHeader className="bg-orange-100/50">
        <CardTitle className="flex items-center gap-2 text-orange-900">
          <Navigation className="h-5 w-5" />
          Human-in-the-Loop: Route Confirmation
        </CardTitle>
        <p className="text-sm text-orange-800">{message}</p>
      </CardHeader>
      <CardContent className="space-y-4 pt-4">
        {/* Route Summary */}
        <div className="bg-white rounded-lg p-4 border">
          <h3 className="font-semibold mb-3 flex items-center gap-2">
            <MapPin className="h-4 w-4" />
            Route Details
          </h3>
          <div className="grid grid-cols-3 gap-4 text-sm">
            <div className="text-center">
              <div className="text-2xl font-bold text-blue-600">{formatDistance(routeSummary.distance)}</div>
              <div className="text-muted-foreground">Distance</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-green-600 flex items-center justify-center gap-1">
                <Clock className="h-5 w-5" />
                {formatTime(routeSummary.time)}
              </div>
              <div className="text-muted-foreground">Duration</div>
            </div>
            <div className="text-center">
              <Badge variant="outline" className="text-sm">
                {routeSummary.mode || "Unknown"}
              </Badge>
              <div className="text-muted-foreground mt-1">Mode</div>
            </div>
          </div>
        </div>

        {/* Feedback Section */}
        <div className="space-y-3">
          <div className="flex items-center gap-2">
            <MessageSquare className="h-4 w-4" />
            <span className="text-sm font-medium">Additional feedback (optional):</span>
          </div>
          <Textarea
            placeholder="Any specific preferences or modifications you'd like to suggest..."
            value={feedback}
            onChange={(e) => setFeedback(e.target.value)}
            className="min-h-[80px]"
          />
        </div>

        {/* Action Buttons */}
        <div className="flex items-center justify-between pt-4 border-t bg-white rounded-lg p-3">
          <p className="text-sm text-muted-foreground">Do you approve this route?</p>

          <div className="flex gap-3">
            <Button
              variant="outline"
              onClick={handleReject}
              className="border-red-300 text-red-700 hover:bg-red-50 bg-transparent"
            >
              ❌ Modify Route
            </Button>
            <Button
              onClick={handleConfirm}
              className="bg-gradient-to-r from-green-500 to-blue-600 hover:from-green-600 hover:to-blue-700"
            >
              ✅ Approve Route
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
