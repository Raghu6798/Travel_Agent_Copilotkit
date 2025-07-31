"use client";

import { useEffect, useRef, useState } from "react";
import type { Place } from "../types/place";
import { transformRouteToGeoJSON } from "../helpers/geo_utils";
import type { Feature } from "geojson"; // For better type safety

// We will load Leaflet dynamically, so we initialize its type as any.
let L: any = null;

/**
 * Props for the MapContainer component.
 */
interface MapContainerProps {
  /** Array of start/end places to be marked on the map. */
  places: Place[];
  /** Array containing the raw route data from the agent's state. */
  routes: any[];
  /** Array of Points of Interest to be marked on the map. */
  pois: any[];
  /** The currently selected place, for potential highlighting (future use). */
  selectedPlace: Place | null;
  /** Callback function when a place marker is clicked. */
  onSelectPlace: (place: Place) => void;
}

/**
 * A client-side component that renders an interactive Leaflet map.
 * It dynamically displays markers for places, a polyline for routes,
 * and icons for points of interest based on the props received from the agent.
 */
export function MapContainer({
  places,
  routes,
  pois,
  selectedPlace,
  onSelectPlace,
}: MapContainerProps) {
  // Refs to hold the Leaflet map instance and layers to easily add/remove them.
  const mapRef = useRef<any>(null); // Ref for the map instance
  const markersRef = useRef<any[]>([]); // Ref for place markers
  const routeLayerRef = useRef<any>(null); // Ref for the route polyline layer
  const poiLayerRef = useRef<any>(null); // Ref for the POI markers layer
  const [isLoaded, setIsLoaded] = useState(false); // State to track if Leaflet is loaded

  // --- 1. DYNAMICALLY LOAD LEAFLET ---
  // This useEffect runs only once to load the Leaflet library on the client-side.
  useEffect(() => {
    const initLeaflet = async () => {
      if (typeof window !== "undefined" && !L) {
        // Dynamically import the leaflet library
        const leaflet = await import("leaflet");
        // Import the CSS for Leaflet
        await import("leaflet/dist/leaflet.css");
        L = leaflet.default;

        // Fix for a common issue with webpack and default marker icons
        delete (L.Icon.Default.prototype as any)._getIconUrl;
        L.Icon.Default.mergeOptions({
          iconRetinaUrl: "https://unpkg.com/leaflet@1.7.1/dist/images/marker-icon-2x.png",
          iconUrl: "https://unpkg.com/leaflet@1.7.1/dist/images/marker-icon.png",
          shadowUrl: "https://unpkg.com/leaflet@1.7.1/dist/images/marker-shadow.png",
        });
        
        setIsLoaded(true); // Signal that Leaflet is ready
      }
    };
    initLeaflet();
  }, []);

  // --- 2. INITIALIZE THE MAP ---
  // This runs once after Leaflet has been loaded to create the map instance.
  useEffect(() => {
    if (!isLoaded || !L || mapRef.current) return; // Exit if not ready
    
    // Create the map and attach it to the 'map' div
    mapRef.current = L.map("map").setView([20, 0], 2); // Default view
    
    // Add the OpenStreetMap tile layer
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "© OpenStreetMap contributors",
    }).addTo(mapRef.current);
    
    // Cleanup function to remove the map instance when the component unmounts
    return () => {
      if (mapRef.current) {
        mapRef.current.remove();
        mapRef.current = null;
      }
    };
  }, [isLoaded]);

  // --- 3. UPDATE PLACE MARKERS ---
  // This hook re-runs whenever the `places` prop changes.
  useEffect(() => {
    if (!mapRef.current || !L) return;

    // Clear any existing markers from the map
    markersRef.current.forEach((marker) => mapRef.current?.removeLayer(marker));
    markersRef.current = [];

    if (places.length === 0) return; // Exit if there are no places to show

    const newMarkers = places.map(place => {
      const marker = L.marker([place.lat, place.lon])
        .bindPopup(`<b>${place.name || "Location"}</b><br>${place.formatted}`);
      marker.on("click", () => onSelectPlace(place));
      return marker;
    });

    markersRef.current = newMarkers;
    // Add all new markers as a group and fit the map bounds to them
    const group = L.featureGroup(newMarkers).addTo(mapRef.current);
    mapRef.current.fitBounds(group.getBounds().pad(0.2));
  }, [places, onSelectPlace, isLoaded]);

  // --- 4. RENDER THE ROUTE POLYLINE ---
  // This hook re-runs whenever the `routes` prop changes.
  useEffect(() => {
    if (!mapRef.current || !L) return;

    // First, clear any old route layer from the map
    if (routeLayerRef.current) {
      mapRef.current.removeLayer(routeLayerRef.current);
    }

    // Check if there is new route data to display
    if (routes && routes.length > 0) {
      // Use our helper to transform the raw API data into valid GeoJSON
      const routeGeoJSON = transformRouteToGeoJSON(routes[0]);
      
      if (routeGeoJSON) {
        // Create a GeoJSON layer with the route and style it
        routeLayerRef.current = L.geoJSON(routeGeoJSON, {
          style: { color: "#3b82f6", weight: 5, opacity: 0.8 },
        }).addTo(mapRef.current);

        // Zoom the map to fit the entire route
        mapRef.current.fitBounds(routeLayerRef.current.getBounds().pad(0.2));
      }
    }
  }, [routes, isLoaded]);

  // --- 5. RENDER POI MARKERS ---
  // This hook re-runs whenever the `pois` prop changes.
  useEffect(() => {
    if (!mapRef.current || !L) return;

    // Clear any old POI layer
    if (poiLayerRef.current) {
      mapRef.current.removeLayer(poiLayerRef.current);
    }
    
    if (pois && pois.length > 0) {
      // Define a custom icon for POIs to distinguish them from place markers
      const poiIcon = L.icon({
        iconUrl: 'https://cdn-icons-png.flaticon.com/512/684/684908.png', // Simple red pin
        iconSize: [25, 41],
        iconAnchor: [12, 41],
        popupAnchor: [1, -34],
      });

      const poiMarkers = pois.map(poi => {
        return L.marker([poi.lat, poi.lon], { icon: poiIcon })
            .bindPopup(`<b>${poi.name || 'Point of Interest'}</b><br>${poi.categories.join(', ')}`);
      });
      
      // Add the new POI markers to the map as a single layer group
      poiLayerRef.current = L.featureGroup(poiMarkers).addTo(mapRef.current);
    }
  }, [pois, isLoaded]);

  // The div that will contain the map
  return <div id="map" className="w-full h-full bg-gray-200" />;
}