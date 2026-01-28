import httpx
from urllib.parse import quote
from typing import List, Dict, Any
from .base_discovery import BaseDiscovery
from ...utils.rate_limiter import RateLimiter


class WebSearchDiscovery(BaseDiscovery):
    def __init__(self):
        self.rate_limiter = RateLimiter()
    
    async def search_businesses(self, city: str, category: str, 
                               language: str = "tr", limit: int = 50) -> List[Dict[str, Any]]:
        # Generate search queries
        queries = self._generate_queries(city, category, language)
        
        results = []
        for query in queries:
            await self.rate_limiter.wait()
            search_results = await self._search_duckduckgo(query)
            
            for result in search_results[:limit // len(queries)]:
                normalized = self.normalize_result(result)
                normalized["source"] = "web_search"
                normalized["city"] = city
                normalized["category"] = category
                results.append(normalized)
        
        return results[:limit]
    
    def normalize_result(self, raw_result: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "business_name": self._extract_business_name(raw_result),
            "website": raw_result.get("url", ""),
            "snippet": raw_result.get("snippet", ""),
            "score": 0.5,  # Default score for web search
            "title": raw_result.get("title", "")
        }
    
    def _generate_queries(self, city: str, category: str, language: str) -> List[str]:
        queries = []
        
        if language == "tr":
            queries.extend([
                f"{city} {category}",
                f"{city} {category} iletişim",
                f"{city} {category} web sitesi"
            ])
        else:
            queries.extend([
                f"{city} {category}",
                f"{city} {category} contact",
                f"{city} {category} website"
            ])
        
        return queries
    
    async def _search_duckduckgo(self, query: str) -> List[Dict[str, Any]]:
        """Use DuckDuckGo instant answers API for web search"""
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(
                    "https://api.duckduckgo.com/",
                    params={
                        "q": query,
                        "format": "json",
                        "no_html": 1,
                        "skip_disambig": 1
                    },
                    headers={
                        "User-Agent": "Mozilla/5.0 (compatible; IgnisferBot/1.0)"
                    }
                )
                
                if response.status_code != 200:
                    return []
                
                data = response.json()
                results = []
                
                # Extract related topics as results
                for topic in data.get("RelatedTopics", []):
                    if "Text" in topic and "FirstURL" in topic:
                        results.append({
                            "title": topic.get("Text", "").split(" - ")[0],
                            "url": topic.get("FirstURL", ""),
                            "snippet": topic.get("Text", "")
                        })
                
                return results
                
        except Exception:
            return []
    
    def _extract_business_name(self, raw_result: Dict[str, Any]) -> str:
        title = raw_result.get("title", "")
        # Remove common suffixes
        suffixes = [" -", "|", "•", "»"]
        for suffix in suffixes:
            if suffix in title:
                title = title.split(suffix)[0].strip()
        return title