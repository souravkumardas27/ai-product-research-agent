"""
Competitor Analysis Agent powered by Gemini 2.0 Flash.
Uses Competitor Scraper Tool for competitive intelligence.
"""

import json
from typing import Any, Dict, List
import google.generativeai as genai

from ..config import settings, get_logger
from ..tools import CompetitorScraperTool
from ..memory import memory_bank

logger = get_logger(__name__)


class CompetitorAnalysisAgent:
    """Analyzes competitors and provides competitive intelligence."""
    
    def __init__(self):
        self.name = "CompetitorAnalysisAgent"
        self.model_name = settings.flash_model
        self.scraper_tool = CompetitorScraperTool()
        
        genai.configure(api_key=settings.google_api_key)
        self.model = genai.GenerativeModel(
            model_name=self.model_name,
            generation_config={
                "temperature": 0.6,
                "max_output_tokens": 8192,
            }
        )
        
        logger.info(f"Competitor Analysis Agent initialized")
    
    async def analyze(self, product_idea: str, **kwargs) -> Dict[str, Any]:
        """Analyze competitors for a product idea."""
        logger.info(f"Starting competitor analysis", product=product_idea)
        
        try:
            # Scrape competitor data
            competitors = self.scraper_tool.scrape_multiple_competitors(
                product_idea,
                num_competitors=5
            )
            
            # Build prompt
            prompt = f"""Analyze these competitors for the product idea: {product_idea}

Competitor Data:
{json.dumps(competitors, indent=2)}

Provide a competitive analysis in JSON format:
{{
    "competitive_landscape": "Overview of competitive environment",
    "key_competitors": [
        {{
            "name": "competitor name",
            "market_position": "leader/challenger/niche",
            "strengths": ["strength1", "strength2"],
            "weaknesses": ["weakness1", "weakness2"],
            "differentiation_opportunity": "how to differentiate"
        }}
    ],
    "market_gaps": ["gap1", "gap2"],
    "competitive_advantages": ["advantage1", "advantage2"],
    "threats": ["threat1", "threat2"],
    "recommended_positioning": "positioning strategy",
    "competitive_intensity_score": 0.75
}}

Provide ONLY the JSON response."""
            
            response = self.model.generate_content(prompt)
            report = self._parse_response(response.text)
            
            # Store in memory
            memory_bank.store(
                category="competitor_analysis",
                content=report,
                importance=0.85,
                metadata={"product_idea": product_idea}
            )
            
            logger.info(f"Competitor analysis completed")
            return report
            
        except Exception as e:
            logger.error(f"Competitor analysis failed", error=str(e))
            return {"error": str(e), "agent": self.name}
    
    def _parse_response(self, response_text: str) -> Dict[str, Any]:
        """Parse Gemini response."""
        try:
            response_text = response_text.strip()
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            return json.loads(response_text.strip())
        except:
            return {"raw_response": response_text}


competitor_analysis_agent = CompetitorAnalysisAgent()
