"use client"; // Correct "use client" directive at the very top

import React, { useState } from "react";
// --- THE FIX: Import useCoAgent instead of useCopilotState ---
import { CopilotKit, useCoAgent } from "@copilotkit/react-core";
import { CopilotChat } from "@copilotkit/react-ui";
import { MapContainer } from "../components/map-container";
import type { Place } from "../types/place";
import "@copilotkit/react-ui/styles.css";

// This is the "Dashboard" component that contains the actual UI.
const TravelAgentDashboard = () => {
  // --- THE FIX: Call useCoAgent to connect to your backend agent ---
  const agent = useCoAgent({
    name: "sample_agent", // This MUST match the name in your demo.py
  });

  // The agent's state is inside the `state` property.
  // We add a fallback `{}` to prevent errors on the first render before the state is synced.
  const { places, routes, pois, itinerary } = agent.state || {};

  // Local state is only for UI interactions, like a clicked marker.
  const [selectedPlace, setSelectedPlace] = useState<Place | null>(null);

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="border-b bg-white shadow-sm">
        <div className="container mx-auto px-4 py-4">
          <h1 className="text-2xl font-bold text-gray-800">Autonomous AI Travel Agent</h1>
          <p className="text-gray-500">
            Plan your next trip in a single command. The AI will find places, create a route, and discover points of interest for you.
          </p>
        </div>
      </header>

      <div className="container mx-auto px-4 py-6">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Chat & Itinerary Panel */}
          <div className="flex flex-col gap-6">
            <div className="h-[500px]">
              <CopilotChat
                className="h-full rounded-lg border shadow-md"
              />
            </div>
            {/* Final Itinerary Display */}
            {itinerary && (
              <div className="bg-white rounded-lg shadow-md border p-4">
                <h3 className="font-semibold text-lg mb-2">Your Trip Itinerary</h3>
                <pre className="text-sm text-gray-700 whitespace-pre-wrap font-sans">
                  {itinerary}
                </pre>
              </div>
            )}
          </div>

          {/* Map Panel */}
          <div className="h-[800px] bg-white rounded-lg shadow-md border overflow-hidden">
            <MapContainer
              places={places || []}
              routes={routes || []}
              pois={pois || []}
              selectedPlace={selectedPlace}
              onSelectPlace={setSelectedPlace}
            />
          </div>
        </div>
      </div>
    </div>
  );
};

// This is the main Page component that will be rendered.
// It wraps the dashboard with the CopilotKit provider.
const AutonomousTravelAgentPage: React.FC = () => {
  return (
    <CopilotKit
      // IMPORTANT: Ensure this URL points to your running FastAPI backend
      runtimeUrl={process.env.NEXT_PUBLIC_COPILOTKIT_RUNTIME_URL}
      // The `agent` prop is not needed here when using useCoAgent inside
    >
      <TravelAgentDashboard />
    </CopilotKit>
  );
};

export default AutonomousTravelAgentPage;
