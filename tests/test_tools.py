"""
Unit tests for tools package.
"""

import pytest
from src.tools import (
    GoogleSearchTool,
    CompetitorScraperTool,
    PricingCalculatorTool,
    TrendScoreTool
)


class TestGoogleSearchTool:
    """Tests for Google Search Tool."""
    
    def test_search_returns_results(self):
        """Test that search returns results."""
        tool = GoogleSearchTool()
        results = tool.search("AI task management", num_results=5)
        
        assert len(results) == 5
        assert all("title" in r for r in results)
        assert all("url" in r for r in results)
    
    def test_search_news(self):
        """Test news search."""
        tool = GoogleSearchTool()
        results = tool.search_news("AI trends", num_results=3)
        
        assert len(results) == 3
        assert all("source" in r for r in results)
    
    def test_search_trends(self):
        """Test trend search."""
        tool = GoogleSearchTool()
        result = tool.search_trends("SaaS")
        
        assert "trend_score" in result
        assert "trending" in result


class TestCompetitorScraperTool:
    """Tests for Competitor Scraper Tool."""
    
    def test_scrape_competitor(self):
        """Test competitor scraping."""
        tool = CompetitorScraperTool()
        result = tool.scrape_competitor("TestCompany")
        
        assert "name" in result
        assert "pricing" in result
        assert "features" in result
    
    def test_scrape_multiple(self):
        """Test multiple competitor scraping."""
        tool = CompetitorScraperTool()
        results = tool.scrape_multiple_competitors("SaaS", num_competitors=3)
        
        assert len(results) == 3


class TestPricingCalculatorTool:
    """Tests for Pricing Calculator Tool."""
    
    def test_calculate_pricing(self):
        """Test pricing calculation."""
        tool = PricingCalculatorTool()
        result = tool.calculate_pricing("SaaS", "SMB")
        
        assert "recommended_model" in result
        assert "pricing_tiers" in result
        assert "cost_breakdown" in result
    
    def test_pricing_tiers(self):
        """Test pricing tier generation."""
        tool = PricingCalculatorTool()
        result = tool.calculate_pricing("SaaS", "enterprise")
        
        assert len(result["pricing_tiers"]) >= 3


class TestTrendScoreTool:
    """Tests for Trend Score Tool."""
    
    def test_analyze_trend(self):
        """Test trend analysis."""
        tool = TrendScoreTool()
        result = tool.analyze_trend("AI automation")
        
        assert "overall_trend_score" in result
        assert "trend_direction" in result
        assert "historical_data" in result
    
    def test_trend_score_range(self):
        """Test trend score is in valid range."""
        tool = TrendScoreTool()
        result = tool.analyze_trend("test product")
        
        score = result["overall_trend_score"]
        assert 0.0 <= score <= 1.0
