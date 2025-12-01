"""
Market Research Agent powered by Gemini 2.0 Flash.
Uses Google Search Tool for market intelligence gathering.
"""

import json
from typing import Any, Dict, List, Optional
import google.generativeai as genai

from ..config import settings, get_logger
from ..tools import GoogleSearchTool
from ..memory import memory_bank

logger = get_logger(__name__)


class MarketResearchAgent:
    """
    Market research agent that analyzes market opportunities,
    trends, and provides comprehensive market intelligence.
    """
    
    def __init__(self):
        self.name = "MarketResearchAgent"
        self.model_name = settings.flash_model
        self.search_tool = GoogleSearchTool()
        
        # Configure Gemini
        genai.configure(api_key=settings.google_api_key)
        self.model = genai.GenerativeModel(
            model_name=self.model_name,
            generation_config={
                "temperature": 0.7,
                "top_p": 0.95,
                "top_k": 40,
                "max_output_tokens": 8192,
            },
            safety_settings=[
                {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
                {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
                {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
                {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
            ]
        )
        
        logger.info(f"Market Research Agent initialized", model=self.model_name)
    
    async def research(self, product_idea: str, **kwargs) -> Dict[str, Any]:
        """
        Conduct market research for a product idea.
        
        Args:
            product_idea: Product idea description
            **kwargs: Additional parameters
            
        Returns:
            Market research report with insights and recommendations
        """
        logger.info(f"Starting market research", product=product_idea)
        
        try:
            # Gather market data using search tool
            search_results = self.search_tool.search(
                f"{product_idea} market analysis trends",
                num_results=10
            )
            
            news_results = self.search_tool.search_news(
                product_idea,
                num_results=5
            )
            
            trend_data = self.search_tool.search_trends(product_idea)
            
            # Build context for Gemini
            context = self._build_context(
                product_idea,
                search_results,
                news_results,
                trend_data
            )
            
            # Generate market research report using Gemini
            prompt = self._build_prompt(product_idea, context)
            response = self.model.generate_content(prompt)
            
            # Parse response
            report = self._parse_response(response.text)
            
            # Store in memory
            memory_bank.store(
                category="market_research",
                content=report,
                importance=0.9,
                metadata={"product_idea": product_idea}
            )
            
            logger.info(f"Market research completed", product=product_idea)
            
            return report
            
        except Exception as e:
            logger.error(f"Market research failed", error=str(e))
            return {
                "error": str(e),
                "agent": self.name,
                "product_idea": product_idea
            }
    
    def _build_context(
        self,
        product_idea: str,
        search_results: List[Dict],
        news_results: List[Dict],
        trend_data: Dict
    ) -> str:
        """Build context from gathered data."""
        context_parts = [
            "# Market Data\n",
            f"## Search Results ({len(search_results)} sources):\n"
        ]
        
        for result in search_results[:5]:
            context_parts.append(
                f"- {result['title']}: {result['snippet']}\n"
            )
        
        context_parts.append(f"\n## Recent News ({len(news_results)} articles):\n")
        for news in news_results:
            context_parts.append(
                f"- {news['title']} ({news['source']})\n"
            )
        
        context_parts.append(f"\n## Trend Data:\n")
        context_parts.append(f"Trending: {trend_data.get('trending', 'Unknown')}\n")
        context_parts.append(f"Trend Score: {trend_data.get('trend_score', 0)}\n")
        
        return "".join(context_parts)
    
    def _build_prompt(self, product_idea: str, context: str) -> str:
        """Build prompt for Gemini."""
        return f"""You are a market research expert analyzing a new product idea.

Product Idea: {product_idea}

{context}

Provide a comprehensive market research report in JSON format with the following structure:
{{
    "market_overview": "Overall market description and size",
    "target_audience": {{
        "primary": "Primary target audience description",
        "secondary": "Secondary target audience",
        "demographics": ["demographic1", "demographic2"]
    }},
    "market_size": {{
        "tam": "Total Addressable Market estimate",
        "sam": "Serviceable Addressable Market",
        "som": "Serviceable Obtainable Market"
    }},
    "trends": [
        {{"trend": "trend name", "impact": "high/medium/low", "description": "details"}}
    ],
    "opportunities": ["opportunity1", "opportunity2"],
    "challenges": ["challenge1", "challenge2"],
    "recommendations": ["recommendation1", "recommendation2"],
    "market_readiness_score": 0.85
}}

Provide ONLY the JSON response, no additional text."""
    
    def _parse_response(self, response_text: str) -> Dict[str, Any]:
        """Parse Gemini response."""
        try:
            # Extract JSON from response
            response_text = response_text.strip()
            
            # Remove markdown code blocks if present
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            
            return json.loads(response_text.strip())
            
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse JSON response", error=str(e))
            # Return structured fallback
            return {
                "market_overview": response_text[:500],
                "error": "Failed to parse structured response",
                "raw_response": response_text
            }


# Create singleton instance
market_research_agent = MarketResearchAgent()
