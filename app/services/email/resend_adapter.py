import httpx
from typing import Dict, Any
from .base_email import BaseEmailService
from ...config import settings


class ResendAdapter(BaseEmailService):
    def __init__(self):
        self.api_key = settings.resend_api_key
        self.from_email = settings.smtp_from_email
        self.from_name = settings.smtp_from_name
        self.base_url = "https://api.resend.com"
    
    async def send_email(self, to_email: str, subject: str, 
                        html_content: str, text_content: str = None) -> Dict[str, Any]:
        if not self.api_key:
            return {
                "status": "error",
                "provider": self.get_provider_name(),
                "error_message": "Resend API key not configured"
            }
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "from": f"{self.from_name} <{self.from_email}>",
                "to": [to_email],
                "subject": subject,
                "html": html_content
            }
            
            if text_content:
                payload["text"] = text_content
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/emails",
                    headers=headers,
                    json=payload
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "status": "sent",
                        "provider": self.get_provider_name(),
                        "message_id": data.get("id")
                    }
                else:
                    return {
                        "status": "error",
                        "provider": self.get_provider_name(),
                        "error_message": response.text
                    }
                    
        except Exception as e:
            return {
                "status": "error",
                "provider": self.get_provider_name(),
                "error_message": str(e)
            }
    
    def get_provider_name(self) -> str:
        return "resend"