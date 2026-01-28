import asyncio
import click
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from .db import SessionLocal, engine, Base
from .models import Lead
from .repositories.lead_repository import LeadRepository
from .services.discovery.google_places import GooglePlacesDiscovery
from .services.discovery.web_search import WebSearchDiscovery
from .services.enrichment.contact_info import ContactInfoService
from .services.email.smtp_adapter import SMTPAdapter
from .services.email.resend_adapter import ResendAdapter
from .services.email.templates import EmailTemplateService
from .utils.validators import generate_unsubscribe_token, normalize_url
from .utils.helpers import export_to_csv, generate_filename
from .config import settings


# Create tables
Base.metadata.create_all(bind=engine)


@click.group()
def cli():
    """Ignisfer Lead Automation CLI"""
    pass


@cli.command()
@click.option('--cities', '-c', required=True, help='Comma-separated list of cities')
@click.option('--categories', '-k', required=True, help='Comma-separated list of categories')
@click.option('--limit', '-l', default=50, help='Maximum results per city/category')
@click.option('--language', default='tr', help='Language (tr/en)')
def discover(cities: str, categories: str, limit: int, language: str):
    """Discover businesses in specified cities and categories"""
    city_list = [c.strip() for c in cities.split(',')]
    category_list = [k.strip() for k in categories.split(',')]
    
    click.echo(f"🔍 Discovering businesses in {city_list} for categories: {category_list}")
    
    db = SessionLocal()
    repo = LeadRepository(db)
    
    # Initialize discovery services
    google_discovery = GooglePlacesDiscovery()
    web_discovery = WebSearchDiscovery()
    
    total_found = 0
    
    try:
        for city in city_list:
            for category in category_list:
                click.echo(f"📍 Searching: {city} - {category}")
                
                # Try Google Places first
                results = asyncio.run(google_discovery.search_businesses(
                    city, category, language, limit
                ))
                
                # Fallback to web search if no results
                if not results:
                    click.echo("🌐 Using web search fallback...")
                    results = asyncio.run(web_discovery.search_businesses(
                        city, category, language, limit
                    ))
                
                # Save results
                for result in results:
                    # Check for duplicates
                    existing = repo.get_by_website(result.get('website', ''))
                    if existing:
                        continue
                    
                    # Generate unsubscribe token
                    result['unsubscribe_token'] = generate_unsubscribe_token()
                    
                    # Normalize URL
                    if result.get('website'):
                        result['website'] = normalize_url(result['website'])
                    
                    lead = repo.create(result)
                    total_found += 1
                
                click.echo(f"✅ Found {len(results)} businesses")
        
        click.echo(f"🎉 Total businesses discovered: {total_found}")
        
    except Exception as e:
        click.echo(f"❌ Error: {e}")
    finally:
        db.close()


@cli.command()
@click.option('--limit', '-l', default=100, help='Maximum leads to process')
def enrich(limit: int):
    """Enrich discovered leads with contact information"""
    click.echo(f"🔧 Enriching up to {limit} leads...")
    
    db = SessionLocal()
    repo = LeadRepository(db)
    contact_service = ContactInfoService()
    
    try:
        leads = repo.get_pending_enrichment(limit)
        click.echo(f"📋 Found {len(leads)} leads to enrich")
        
        processed = 0
        for lead in leads:
            click.echo(f"🔄 Processing: {lead.business_name}")
            
            contact_info = asyncio.run(contact_service.process_lead(lead.website))
            
            if contact_info:
                repo.update_contact_info(lead.id, contact_info)
                repo.update_status(lead.id, "enriched")
                processed += 1
                click.echo(f"✅ Enriched: {lead.business_name}")
            else:
                click.echo(f"⚠️  No contact info found: {lead.business_name}")
        
        click.echo(f"🎉 Enriched {processed} leads")
        
    except Exception as e:
        click.echo(f"❌ Error: {e}")
    finally:
        db.close()


@cli.command()
@click.option('--limit', '-l', default=50, help='Maximum emails to send')
@click.option('--language', default='tr', help='Email language (tr/en)')
def outreach(limit: int, language: str):
    """Send outreach emails to enriched leads"""
    click.echo(f"📧 Sending up to {limit} outreach emails...")
    
    db = SessionLocal()
    repo = LeadRepository(db)
    
    # Initialize email service
    if settings.email_adapter == "resend" and settings.resend_api_key:
        email_service = ResendAdapter()
    else:
        email_service = SMTPAdapter()
    
    template_service = EmailTemplateService()
    
    try:
        leads = repo.get_pending_outreach(limit)
        click.echo(f"📋 Found {len(leads)} leads to contact")
        
        sent = 0
        for lead in leads:
            click.echo(f"📧 Sending to: {lead.email}")
            
            # Prepare email context
            context = {
                "business_name": lead.business_name,
                "city": lead.city,
                "category": lead.category,
                "unsubscribe_token": lead.unsubscribe_token
            }
            
            # Render email
            email_data = template_service.render_email(language, context)
            
            # Send email
            result = asyncio.run(email_service.send_email(
                lead.email,
                email_data["subject"],
                email_data["html_content"],
                email_data["text_content"]
            ))
            
            # Log the result
            repo.log_email({
                "lead_id": lead.id,
                "to_email": lead.email,
                "subject": email_data["subject"],
                "status": result["status"],
                "provider": result["provider"],
                "error_message": result.get("error_message")
            })
            
            if result["status"] == "sent":
                repo.update_status(lead.id, "contacted")
                sent += 1
                click.echo(f"✅ Sent to: {lead.business_name}")
            else:
                click.echo(f"❌ Failed to send to: {lead.business_name} - {result.get('error_message')}")
        
        click.echo(f"🎉 Sent {sent} emails")
        
    except Exception as e:
        click.echo(f"❌ Error: {e}")
    finally:
        db.close()


@cli.command()
@click.option('--cities', '-c', help='Comma-separated list of cities (optional)')
@click.option('--categories', '-k', help='Comma-separated list of categories (optional)')
@click.option('--filename', '-f', help='Output filename (optional)')
def export(cities: str, categories: str, filename: str):
    """Export leads to CSV"""
    click.echo("📊 Exporting leads...")
    
    db = SessionLocal()
    repo = LeadRepository(db)
    
    try:
        city_list = [c.strip() for c in cities.split(',')] if cities else None
        category_list = [k.strip() for k in categories.split(',')] if categories else None
        
        data = repo.export_to_csv_data(city_list, category_list)
        
        if not filename:
            filename = generate_filename("ignisfer_leads")
        
        filepath = export_to_csv(data, filename)
        
        click.echo(f"✅ Exported {len(data)} leads to {filepath}")
        
    except Exception as e:
        click.echo(f"❌ Error: {e}")
    finally:
        db.close()


@cli.command()
def status():
    """Show system status and statistics"""
    click.echo("📊 Ignisfer Lead Automation Status")
    click.echo("=" * 40)
    
    db = SessionLocal()
    repo = LeadRepository(db)
    
    try:
        # Count by status
        discovered = len(repo.search_leads([], [], "discovered", 1000))
        enriched = len(repo.search_leads([], [], "enriched", 1000))
        contacted = len(repo.search_leads([], [], "contacted", 1000))
        do_not_contact = len(repo.search_leads([], [], "do_not_contact", 1000))
        
        click.echo(f"🔍 Discovered: {discovered}")
        click.echo(f"🔧 Enriched: {enriched}")
        click.echo(f"📧 Contacted: {contacted}")
        click.echo(f"🚫 Do Not Contact: {do_not_contact}")
        click.echo(f"📈 Total: {discovered + enriched + contacted + do_not_contact}")
        
        # Email configuration
        click.echo(f"\n📧 Email Adapter: {settings.email_adapter}")
        click.echo(f"🌐 Rate Limit: {settings.rate_limit_per_minute}/min, {settings.rate_limit_per_hour}/hour")
        
    except Exception as e:
        click.echo(f"❌ Error: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    cli()