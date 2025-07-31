// This file will contain utility functions for handling geographic data.

/**
 * Transforms the raw route data from the Geoapify Routing API
 * into a standard GeoJSON Feature that Leaflet can easily render.
 *
 * @param {any} routeData - The raw route object from the agent state,
 *                          which is expected to be a Geoapify routing API response.
 * @returns {GeoJSON.Feature | null} A GeoJSON Feature object with LineString
 *                                   geometry, or null if the input is invalid.
 */
export const transformRouteToGeoJSON = (routeData: any): GeoJSON.Feature | null => {
  // --- Input Validation ---
  // The Geoapify API returns a FeatureCollection in a `features` array.
  // We are interested in the first feature, which contains the main route.
  if (
    !routeData ||
    !routeData.features ||
    !Array.isArray(routeData.features) ||
    routeData.features.length === 0
  ) {
    console.error("Invalid or empty route data provided:", routeData);
    return null;
  }

  const mainRouteFeature = routeData.features[0];

  // The feature must have a 'geometry' object, which defines the route's path.
  if (!mainRouteFeature.geometry) {
    console.error("Route feature is missing geometry:", mainRouteFeature);
    return null;
  }

  // --- Transformation ---
  // We construct a valid GeoJSON Feature object. Leaflet's L.geoJSON()
  // layer works best with a Feature or FeatureCollection.
  // By returning a single Feature, we keep it simple.
  const geoJsonFeature: GeoJSON.Feature = {
    type: "Feature",
    properties: {
      // You can copy over properties from the original data if needed
      ...mainRouteFeature.properties,
    },
    geometry: mainRouteFeature.geometry, // This is the crucial part (usually a LineString)
  };

  return geoJsonFeature;
};