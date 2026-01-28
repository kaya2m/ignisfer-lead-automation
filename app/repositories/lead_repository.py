from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from ..models import Lead, EmailLog
from .base_repository import BaseRepository


class LeadRepository(BaseRepository):
    def create(self, lead_data: Dict[str, Any]) -> Lead:
        lead = Lead(**lead_data)
        self.db.add(lead)
        self.db.commit()
        self.db.refresh(lead)
        return lead
    
    def get_by_id(self, lead_id: int) -> Optional[Lead]:
        return self.db.query(Lead).filter(Lead.id == lead_id).first()
    
    def get_by_email(self, email: str) -> Optional[Lead]:
        return self.db.query(Lead).filter(Lead.email == email).first()
    
    def get_by_website(self, website: str) -> Optional[Lead]:
        return self.db.query(Lead).filter(Lead.website == website).first()
    
    def get_by_domain(self, domain: str) -> List[Lead]:
        return self.db.query(Lead).filter(Lead.website.like(f"%{domain}%")).all()
    
    def get_by_unsubscribe_token(self, token: str) -> Optional[Lead]:
        return self.db.query(Lead).filter(Lead.unsubscribe_token == token).first()
    
    def get_pending_enrichment(self, limit: int = 100) -> List[Lead]:
        return self.db.query(Lead).filter(
            Lead.status == "discovered",
            Lead.website.isnot(None)
        ).limit(limit).all()
    
    def get_pending_outreach(self, limit: int = 100) -> List[Lead]:
        return self.db.query(Lead).filter(
            Lead.status == "enriched",
            Lead.email.isnot(None),
            Lead.status != "do_not_contact"
        ).limit(limit).all()
    
    def update_status(self, lead_id: int, status: str) -> Lead:
        lead = self.get_by_id(lead_id)
        if lead:
            lead.status = status
            self.db.commit()
            self.db.refresh(lead)
        return lead
    
    def update_contact_info(self, lead_id: int, contact_data: Dict[str, Any]) -> Lead:
        lead = self.get_by_id(lead_id)
        if lead:
            for key, value in contact_data.items():
                setattr(lead, key, value)
            self.db.commit()
            self.db.refresh(lead)
        return lead
    
    def mark_do_not_contact(self, lead_id: int) -> Lead:
        return self.update_status(lead_id, "do_not_contact")
    
    def search_leads(self, cities: List[str], categories: List[str], 
                     status: Optional[str] = None, limit: int = 100) -> List[Lead]:
        query = self.db.query(Lead)
        
        if cities:
            query = query.filter(Lead.city.in_(cities))
        
        if categories:
            query = query.filter(Lead.category.in_(categories))
        
        if status:
            query = query.filter(Lead.status == status)
        
        return query.limit(limit).all()
    
    def export_to_csv_data(self, cities: Optional[List[str]] = None,
                           categories: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        query = self.db.query(Lead)
        
        if cities:
            query = query.filter(Lead.city.in_(cities))
        
        if categories:
            query = query.filter(Lead.category.in_(categories))
        
        leads = query.all()
        
        return [
            {
                "business_name": lead.business_name,
                "website": lead.website,
                "email": lead.email,
                "phone": lead.phone,
                "address": lead.address,
                "category": lead.category,
                "city": lead.city,
                "source": lead.source,
                "score": lead.score,
                "status": lead.status,
                "last_contacted_at": lead.last_contacted_at,
                "created_at": lead.created_at
            }
            for lead in leads
        ]
    
    def log_email(self, email_data: Dict[str, Any]) -> EmailLog:
        email_log = EmailLog(**email_data)
        self.db.add(email_log)
        self.db.commit()
        self.db.refresh(email_log)
        return email_log