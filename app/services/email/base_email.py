from abc import ABC, abstractmethod
from typing import Dict, Any, Optional


class BaseEmailService(ABC):
    @abstractmethod
    async def send_email(self, to_email: str, subject: str, 
                        html_content: str, text_content: str = None) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def get_provider_name(self) -> str:
        pass