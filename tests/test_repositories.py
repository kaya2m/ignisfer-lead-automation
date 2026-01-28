import pytest
from unittest.mock import Mock
from app.repositories.lead_repository import LeadRepository
from app.models import Lead


class TestLeadRepository:
    def setup_method(self):
        self.mock_db = Mock()
        self.repo = LeadRepository(self.mock_db)
    
    def test_create_lead(self):
        lead_data = {
            "business_name": "Test Business",
            "category": "camping",
            "city": "Istanbul",
            "website": "https://test.com"
        }
        
        mock_lead = Mock(spec=Lead)
        self.mock_db.add.return_value = None
        self.mock_db.commit.return_value = None
        self.mock_db.refresh.return_value = None
        
        # Mock Lead constructor
        with pytest.mock.patch('app.repositories.lead_repository.Lead') as mock_lead_class:
            mock_lead_class.return_value = mock_lead
            
            result = self.repo.create(lead_data)
            
            mock_lead_class.assert_called_once_with(**lead_data)
            self.mock_db.add.assert_called_once_with(mock_lead)
            self.mock_db.commit.assert_called_once()
            self.mock_db.refresh.assert_called_once_with(mock_lead)
            assert result == mock_lead
    
    def test_update_status(self):
        mock_lead = Mock(spec=Lead)
        mock_lead.id = 1
        
        self.mock_db.query.return_value.filter.return_value.first.return_value = mock_lead
        self.mock_db.commit.return_value = None
        self.mock_db.refresh.return_value = None
        
        result = self.repo.update_status(1, "enriched")
        
        assert mock_lead.status == "enriched"
        self.mock_db.commit.assert_called_once()
        self.mock_db.refresh.assert_called_once_with(mock_lead)
        assert result == mock_lead
    
    def test_get_pending_enrichment(self):
        mock_query = Mock()
        mock_query.filter.return_value.limit.return_value.all.return_value = []
        
        self.mock_db.query.return_value = mock_query
        
        result = self.repo.get_pending_enrichment(50)
        
        self.mock_db.query.assert_called_once()
        mock_query.filter.assert_called_once()
        mock_query.limit.assert_called_once_with(50)
        mock_query.filter.return_value.limit.return_value.all.assert_called_once()
        
        assert isinstance(result, list)