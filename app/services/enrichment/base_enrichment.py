from abc import ABC, abstractmethod
from typing import Dict, Any, Optional


class BaseEnrichment(ABC):
    @abstractmethod
    async def enrich_business(self, website: str) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def extract_contact_info(self, html_content: str, base_url: str) -> Dict[str, Any]:
        pass