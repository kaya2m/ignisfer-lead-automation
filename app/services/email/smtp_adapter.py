import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
# HTML email handled with MIMEText
from typing import Dict, Any, Optional
from .base_email import BaseEmailService
from ...config import settings


class SMTPAdapter(BaseEmailService):
    def __init__(self):
        self.host = settings.smtp_host
        self.port = settings.smtp_port
        self.user = settings.smtp_user
        self.password = settings.smtp_password
        self.from_email = settings.smtp_from_email
        self.from_name = settings.smtp_from_name
    
    async def send_email(self, to_email: str, subject: str, 
                        html_content: str, text_content: str = None) -> Dict[str, Any]:
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f"{self.from_name} <{self.from_email}>"
            msg['To'] = to_email
            
            # Add text part
            if text_content:
                text_part = MIMEText(text_content, 'plain', 'utf-8')
                msg.attach(text_part)
            
            # Add HTML part
            html_part = MIMEText(html_content, 'html', 'utf-8')
            msg.attach(html_part)
            
            # Send email
            with smtplib.SMTP(self.host, self.port) as server:
                server.starttls()
                server.login(self.user, self.password)
                server.send_message(msg)
            
            return {
                "status": "sent",
                "provider": self.get_provider_name(),
                "message_id": f"smtp_{hash(to_email + subject)}"
            }
            
        except Exception as e:
            return {
                "status": "error",
                "provider": self.get_provider_name(),
                "error_message": str(e)
            }
    
    def get_provider_name(self) -> str:
        return "smtp"