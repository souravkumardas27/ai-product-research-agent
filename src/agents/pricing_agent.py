"""
Pricing Model Agent powered by Gemini 2.0 Flash.
Uses Pricing Calculator Tool for pricing strategy.
"""

import json
from typing import Any, Dict
import google.generativeai as genai

from ..config import settings, get_logger
from ..tools import PricingCalculatorTool
from ..memory import memory_bank

logger = get_logger(__name__)


class PricingModelAgent:
    """Generates pricing models and strategies."""
    
    def __init__(self):
        self.name = "PricingModelAgent"
        self.model_name = settings.flash_model
        self.pricing_tool = PricingCalculatorTool()
        
        genai.configure(api_key=settings.google_api_key)
        self.model = genai.GenerativeModel(
            model_name=self.model_name,
            generation_config={"temperature": 0.5, "max_output_tokens": 8192}
        )
        
        logger.info(f"Pricing Model Agent initialized")
    
    async def generate_pricing(
        self,
        product_idea: str,
        product_type: str = "SaaS",
        target_market: str = "SMB",
        **kwargs
    ) -> Dict[str, Any]:
        """Generate pricing model for a product."""
        logger.info(f"Generating pricing model", product=product_idea)
        
        try:
            # Calculate pricing using tool
            pricing_data = self.pricing_tool.calculate_pricing(
                product_type=product_type,
                target_market=target_market
            )
            
            # Enhance with Gemini analysis
            prompt = f"""Analyze and enhance this pricing model for: {product_idea}

Product Type: {product_type}
Target Market: {target_market}

Calculated Pricing Data:
{json.dumps(pricing_data, indent=2)}

Provide enhanced pricing strategy in JSON format:
{{
    "pricing_model": "recommended model type",
    "pricing_tiers": [
        {{
            "name": "tier name",
            "monthly_price": 29.99,
            "annual_price": 299.99,
            "features": ["feature1", "feature2"],
            "target_customer": "customer segment"
        }}
    ],
    "cost_analysis": {{
        "monthly_costs": 5000,
        "break_even_customers": 100,
        "target_margin": 0.70
    }},
    "pricing_strategy": "strategy description",
    "upsell_opportunities": ["opportunity1", "opportunity2"],
    "discount_strategy": "discount approach",
    "value_proposition": "pricing value prop"
}}

Provide ONLY the JSON response."""
            
            response = self.model.generate_content(prompt)
            report = self._parse_response(response.text)
            
            # Merge with calculated data
            report["calculated_data"] = pricing_data
            
            # Store in memory
            memory_bank.store(
                category="pricing_model",
                content=report,
                importance=0.8,
                metadata={"product_idea": product_idea}
            )
            
            logger.info(f"Pricing model generated")
            return report
            
        except Exception as e:
            logger.error(f"Pricing generation failed", error=str(e))
            return {"error": str(e), "agent": self.name}
    
    def _parse_response(self, response_text: str) -> Dict[str, Any]:
        """Parse Gemini response."""
        try:
            response_text = response_text.strip()
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]
            return json.loads(response_text.strip())
        except:
            return {"raw_response": response_text}


pricing_model_agent = PricingModelAgent()
