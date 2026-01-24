"""
Unit tests for CompetiScout agents
"""

import pytest
from agents import StrategistAgent, FieldAgent, LibrarianAgent, ConsultantAgent
from config import Config


class TestStrategistAgent:
    """Test Strategist Agent"""
    
    def test_create_plan(self):
        """Test plan creation"""
        agent = StrategistAgent()
        query = "CRM software for small businesses"
        
        plan = agent.create_plan(query)
        
        assert plan is not None
        assert "industry" in plan
        assert "steps" in plan
        assert len(plan["steps"]) >= 4
        assert plan["status"] == "planned"
    
    def test_validate_plan(self):
        """Test plan validation"""
        agent = StrategistAgent()
        
        valid_plan = {
            "industry": "Test",
            "steps": [{"step_number": 1}],
            "expected_deliverables": ["SWOT"]
        }
        
        assert agent.validate_plan(valid_plan) is True
        
        invalid_plan = {"industry": "Test"}
        assert agent.validate_plan(invalid_plan) is False


class TestFieldAgent:
    """Test Field Agent"""
    
    def test_search(self):
        """Test basic search functionality"""
        agent = FieldAgent()
        
        results = agent.search("Python programming language")
        
        assert results is not None
        assert "query" in results
        assert "sources" in results
    
    def test_search_history(self):
        """Test search history tracking"""
        agent = FieldAgent()
        
        agent.search("Test query 1")
        agent.search("Test query 2")
        
        stats = agent.get_search_statistics()
        assert stats["total_searches"] == 2


class TestLibrarianAgent:
    """Test Librarian Agent"""
    
    def test_chunk_content(self):
        """Test content chunking"""
        agent = LibrarianAgent()
        
        content = "This is a test. " * 200  # Long content
        chunks = agent.chunk_content(content, chunk_size=100)
        
        assert len(chunks) > 1
        assert all(len(chunk) <= 150 for chunk in chunks)  # Allow overlap
    
    def test_extract_pricing_data(self):
        """Test pricing extraction"""
        agent = LibrarianAgent()
        
        scraped_content = {
            "content": "Our pricing starts at $99.99 per month or €89 per month",
            "url": "https://example.com",
            "tables": []
        }
        
        pricing = agent.extract_pricing_data(scraped_content)
        
        assert len(pricing) >= 2  # Should find both prices


class TestConsultantAgent:
    """Test Consultant Agent"""
    
    def test_swot_extraction(self):
        """Test SWOT summary generation"""
        agent = ConsultantAgent()
        
        mock_report = """
        **STRENGTHS**
        - Strong market position
        - Excellent features
        
        **WEAKNESSES**
        - High pricing
        
        **OPPORTUNITIES**
        - Emerging markets
        
        **THREATS**
        - Competition
        """
        
        swot = agent.generate_swot_summary(mock_report)
        
        assert "strengths" in swot
        assert "weaknesses" in swot
        assert "opportunities" in swot
        assert "threats" in swot
        assert len(swot["strengths"]) >= 1


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
