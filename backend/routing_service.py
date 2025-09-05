# routing_service.py
import httpx
import os
import asyncio
import logging
from typing import List, Tuple, Dict, Optional
from geopy.distance import geodesic

logger = logging.getLogger(__name__)

class RoutingService:
    def __init__(self):
        self.api_key = os.getenv("OPENROUTESERVICE_API_KEY")
        self.base_url = "https://api.openrouteservice.org"
        
        if not self.api_key:
            logger.warning("OpenRouteService API key not found. Using fallback distance calculation.")
    
    async def get_distance_matrix(self, coordinates: List[Tuple[float, float]]) -> Optional[Dict]:
        """
        Get distance and duration matrix between all coordinates
        coordinates: List of (longitude, latitude) tuples
        """
        if not self.api_key:
            return await self._fallback_distance_matrix(coordinates)
        
        try:
            async with httpx.AsyncClient() as client:
                headers = {
                    'Authorization': self.api_key,
                    'Content-Type': 'application/json'
                }
                
                data = {
                    'locations': coordinates,  # [[lng, lat], [lng, lat], ...]
                    'metrics': ['distance', 'duration'],
                    'units': 'km'
                }
                
                response = await client.post(
                    f"{self.base_url}/v2/matrix/driving-car",
                    json=data,
                    headers=headers
                )
                
                if response.status_code == 200:
                    return response.json()
                else:
                    logger.error(f"OpenRouteService API error: {response.status_code}")
                    return await self._fallback_distance_matrix(coordinates)
                    
        except Exception as e:
            logger.error(f"Error calling OpenRouteService: {e}")
            return await self._fallback_distance_matrix(coordinates)
    
    async def _fallback_distance_matrix(self, coordinates: List[Tuple[float, float]]) -> Dict:
        """
        Fallback method using geodesic distance calculation
        """
        n = len(coordinates)
        distances = [[0.0 for _ in range(n)] for _ in range(n)]
        durations = [[0.0 for _ in range(n)] for _ in range(n)]
        
        for i in range(n):
            for j in range(n):
                if i != j:
                    # Convert from (lng, lat) to (lat, lng) for geodesic
                    point1 = (coordinates[i][1], coordinates[i][0])
                    point2 = (coordinates[j][1], coordinates[j][0])
                    
                    # Calculate geodesic distance in kilometers
                    distance_km = geodesic(point1, point2).kilometers
                    distances[i][j] = distance_km
                    
                    # Estimate duration assuming average speed of 40 km/h
                    durations[i][j] = (distance_km / 40) * 3600  # Convert to seconds
        
        return {
            'distances': distances,
            'durations': durations,
            'sources': list(range(n)),
            'destinations': list(range(n))
        }
    
    async def get_route_geometry(self, start: Tuple[float, float], end: Tuple[float, float]) -> Optional[Dict]:
        """
        Get route geometry between two points
        """
        if not self.api_key:
            return None
        
        try:
            async with httpx.AsyncClient() as client:
                headers = {
                    'Authorization': self.api_key,
                    'Content-Type': 'application/json'
                }
                
                data = {
                    'coordinates': [list(start), list(end)],
                    'format': 'geojson'
                }
                
                response = await client.post(
                    f"{self.base_url}/v2/directions/driving-car/geojson",
                    json=data,
                    headers=headers
                )
                
                if response.status_code == 200:
                    return response.json()
                else:
                    logger.error(f"Route geometry API error: {response.status_code}")
                    return None
                    
        except Exception as e:
            logger.error(f"Error getting route geometry: {e}")
            return None
    
    async def geocode_address(self, address: str) -> Optional[Tuple[float, float]]:
        """
        Convert address to coordinates
        Returns (longitude, latitude)
        """
        if not self.api_key:
            return None
        
        try:
            async with httpx.AsyncClient() as client:
                params = {
                    'api_key': self.api_key,
                    'text': address,
                    'size': 1
                }
                
                response = await client.get(
                    f"{self.base_url}/geocode/search",
                    params=params
                )
                
                if response.status_code == 200:
                    data = response.json()
                    if data['features']:
                        coords = data['features'][0]['geometry']['coordinates']
                        return (coords[0], coords[1])  # (lng, lat)
                
                return None
                
        except Exception as e:
            logger.error(f"Error geocoding address: {e}")
            return None

# Global routing service instance
routing_service = RoutingService()