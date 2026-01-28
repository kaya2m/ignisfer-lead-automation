import httpx
from typing import List, Dict, Any
from .base_discovery import BaseDiscovery
from ...config import settings


class GooglePlacesDiscovery(BaseDiscovery):
    def __init__(self):
        self.api_key = settings.google_places_api_key
        self.base_url = "https://maps.googleapis.com/maps/api/place"
    
    async def search_businesses(self, city: str, category: str, 
                               language: str = "tr", limit: int = 50) -> List[Dict[str, Any]]:
        if not self.api_key:
            return []
        
        # Category mapping for Google Places
        category_mapping = {
            "kamping": "campground",
            "karavan": "rv_park", 
            "glamping": "campground",
            "outdoor": "camping_store",
            "camping": "campground",
            "caravan": "rv_park",
            "rv": "rv_park"
        }
        
        search_category = category_mapping.get(category.lower(), category)
        query = f"{search_category} in {city}"
        
        async with httpx.AsyncClient() as client:
            # Text Search
            response = await client.get(
                f"{self.base_url}/textsearch/json",
                params={
                    "query": query,
                    "language": language,
                    "key": self.api_key
                }
            )
            
            if response.status_code != 200:
                return []
            
            data = response.json()
            
            if data.get("status") != "OK":
                return []
            
            results = []
            for place in data.get("results", [])[:limit]:
                normalized = self.normalize_result(place)
                normalized["source"] = "google_places"
                results.append(normalized)
            
            return results
    
    def normalize_result(self, raw_result: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "business_name": raw_result.get("name", ""),
            "category": self._extract_category(raw_result),
            "city": self._extract_city(raw_result),
            "website": raw_result.get("website", ""),
            "address": raw_result.get("formatted_address", ""),
            "phone": raw_result.get("formatted_phone_number", ""),
            "score": raw_result.get("rating", 0.0),
            "location": raw_result.get("geometry", {}).get("location"),
            "place_id": raw_result.get("place_id")
        }
    
    def _extract_category(self, raw_result: Dict[str, Any]) -> str:
        types = raw_result.get("types", [])
        if "campground" in types:
            return "kamping"
        elif "rv_park" in types:
            return "karavan"
        elif "store" in types and any(t in types for t in ["camping", "outdoor"]):
            return "outdoor"
        return "diğer"
    
    def _extract_city(self, raw_result: Dict[str, Any]) -> str:
        address = raw_result.get("formatted_address", "")
        # Simple city extraction - can be improved
        parts = address.split(",")
        if len(parts) > 1:
            return parts[-2].strip()
        return ""