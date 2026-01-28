from fastapi import APIRouter, HTTPException, Request, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from typing import Dict, Any
from ..db import get_db
from ..models import Lead
from ..repositories.lead_repository import LeadRepository
from ..utils.validators import generate_unsubscribe_token

router = APIRouter()


@router.get("/unsubscribe")
async def unsubscribe(token: str, db: Session = Depends(get_db)):
    """Handle unsubscribe requests"""
    if not token:
        raise HTTPException(status_code=400, detail="Token required")
    
    repo = LeadRepository(db)
    lead = repo.get_by_unsubscribe_token(token)
    
    if not lead:
        raise HTTPException(status_code=404, detail="Invalid token")
    
    # Mark as do not contact
    repo.mark_do_not_contact(lead.id)
    
    return {
        "message": "Successfully unsubscribed",
        "business_name": lead.business_name
    }


@router.post("/webhook/email")
async def email_webhook(request: Request, db: Session = Depends(get_db)):
    """Handle email provider webhooks (bounce, complaint, etc.)"""
    try:
        data = await request.json()
        
        # Handle different webhook formats
        provider = data.get("provider", "unknown")
        
        if provider == "resend":
            return await _handle_resend_webhook(data, db)
        elif provider == "sendgrid":
            return await _handle_sendgrid_webhook(data, db)
        else:
            return {"status": "unknown provider"}
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


async def _handle_resend_webhook(data: Dict[str, Any], db: Session):
    """Handle Resend webhook events"""
    event_type = data.get("type")
    email = data.get("data", {}).get("to", [None])[0]
    
    if not email:
        return {"status": "no email found"}
    
    repo = LeadRepository(db)
    lead = repo.get_by_email(email)
    
    if not lead:
        return {"status": "lead not found"}
    
    # Handle different event types
    if event_type in ["bounce", "complaint"]:
        repo.mark_do_not_contact(lead.id)
        
        # Log the event
        repo.log_email({
            "lead_id": lead.id,
            "to_email": email,
            "status": event_type,
            "provider": "resend",
            "error_message": data.get("data", {}).get("reason", "Unknown")
        })
    
    return {"status": "processed"}


async def _handle_sendgrid_webhook(data: Dict[str, Any], db: Session):
    """Handle SendGrid webhook events"""
    events = data if isinstance(data, list) else [data]
    
    repo = LeadRepository(db)
    processed = 0
    
    for event in events:
        email = event.get("email")
        event_type = event.get("event")
        
        if not email:
            continue
        
        lead = repo.get_by_email(email)
        if not lead:
            continue
        
        if event_type in ["bounce", "spamreport", "unsubscribe"]:
            repo.mark_do_not_contact(lead.id)
            
            repo.log_email({
                "lead_id": lead.id,
                "to_email": email,
                "status": event_type,
                "provider": "sendgrid",
                "error_message": event.get("reason", "Unknown")
            })
            
            processed += 1
    
    return {"status": "processed", "count": processed}