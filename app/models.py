from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, Float
from sqlalchemy.sql import func
from .db import Base


class Lead(Base):
    __tablename__ = "leads"
    
    id = Column(Integer, primary_key=True, index=True)
    business_name = Column(String(255), nullable=False, index=True)
    category = Column(String(100), nullable=False, index=True)
    city = Column(String(100), nullable=False, index=True)
    website = Column(String(500))
    email = Column(String(255), index=True)
    phone = Column(String(50))
    address = Column(Text)
    source = Column(String(100))  # google_places, web_search, etc.
    score = Column(Float, default=0.0)
    status = Column(String(50), default="discovered", index=True)  # discovered, enriched, contacted, do_not_contact
    language = Column(String(10), default="tr")
    last_contacted_at = Column(DateTime(timezone=True))
    unsubscribe_token = Column(String(255), unique=True)
    contact_form_url = Column(String(500))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class EmailLog(Base):
    __tablename__ = "email_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, index=True)
    to_email = Column(String(255))
    subject = Column(String(500))
    status = Column(String(50))  # sent, delivered, bounced, complaint
    provider = Column(String(50))
    error_message = Column(Text)
    sent_at = Column(DateTime(timezone=True), server_default=func.now())