from abc import ABC, abstractmethod
from typing import List, Dict, Any


class BaseDiscovery(ABC):
    @abstractmethod
    async def search_businesses(self, city: str, category: str, 
                               language: str = "tr", limit: int = 50) -> List[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def normalize_result(self, raw_result: Dict[str, Any]) -> Dict[str, Any]:
        pass