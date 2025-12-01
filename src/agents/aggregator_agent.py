"""
Aggregator Agent powered by Gemini 2.0 Pro.
Combines all agent outputs into a comprehensive final report.
"""

import json
from typing import Any, Dict, List
import google.generativeai as genai

from ..config import settings, get_logger
from ..memory import memory_bank

logger = get_logger(__name__)


class AggregatorAgent:
    """
    Aggregates all research outputs into a comprehensive business report.
    Uses Gemini 2.0 Pro for superior synthesis capabilities.
    """
    
    def __init__(self):
        self.name = "AggregatorAgent"
        self.model_name = settings.pro_model
        
        genai.configure(api_key=settings.google_api_key)
        self.model = genai.GenerativeModel(
            model_name=self.model_name,
            generation_config={
                "temperature": 0.3,
                "max_output_tokens": 8192,
            }
        )
        
        logger.info(f"Aggregator Agent initialized", model=self.model_name)
    
    async def aggregate(
        self,
        product_idea: str,
        market_research: Dict[str, Any],
        competitor_analysis: Dict[str, Any],
        pricing_model: Dict[str, Any],
        technical_feasibility: Dict[str, Any],
        prototype: Dict[str, Any],
        **kwargs
    ) -> Dict[str, Any]:
        """
        Aggregate all research into final comprehensive report.
        
        Args:
            product_idea: Original product idea
            market_research: Market research results
            competitor_analysis: Competitor analysis results
            pricing_model: Pricing model results
            technical_feasibility: Technical assessment results
            prototype: Prototype and landing page results
            
        Returns:
            Comprehensive final business report
        """
        logger.info(f"Aggregating final report", product=product_idea)
        
        try:
            # Build comprehensive context
            context = self._build_context(
                market_research,
                competitor_analysis,
                pricing_model,
                technical_feasibility,
                prototype
            )
            
            # Generate final report
            prompt = f"""You are a business strategy expert. Synthesize all research into a comprehensive business report.

Product Idea: {product_idea}

{context}

Create a comprehensive final report in JSON format:
{{
    "executive_summary": "High-level overview and key recommendations",
    "product_overview": {{
        "description": "Product description",
        "value_proposition": "Core value proposition",
        "target_market": "Target market description"
    }},
    "market_opportunity": {{
        "market_size": "Market size analysis",
        "growth_potential": "Growth potential assessment",
        "key_trends": ["trend1", "trend2"],
        "target_customers": "Customer segments"
    }},
    "competitive_analysis": {{
        "landscape": "Competitive landscape summary",
        "positioning": "Recommended positioning",
        "differentiation": "Key differentiation factors",
        "competitive_advantages": ["advantage1", "advantage2"]
    }},
    "business_model": {{
        "revenue_model": "Revenue model description",
        "pricing_strategy": "Pricing strategy summary",
        "cost_structure": "Cost structure overview",
        "profitability_outlook": "Profitability assessment"
    }},
    "technical_strategy": {{
        "feasibility": "Technical feasibility summary",
        "tech_stack": "Recommended technology stack",
        "development_timeline": "Development timeline",
        "team_requirements": "Team composition needed"
    }},
    "go_to_market": {{
        "launch_strategy": "Product launch strategy",
        "marketing_channels": ["channel1", "channel2"],
        "customer_acquisition": "Customer acquisition approach",
        "growth_strategy": "Growth strategy outline"
    }},
    "financial_projections": {{
        "initial_investment": "Required investment",
        "break_even_timeline": "Break-even projection",
        "revenue_projections": "Revenue projections",
        "key_metrics": ["metric1", "metric2"]
    }},
    "risks_and_mitigation": [
        {{
            "risk": "Risk description",
            "severity": "high/medium/low",
            "mitigation": "Mitigation strategy"
        }}
    ],
    "recommendations": {{
        "immediate_actions": ["action1", "action2"],
        "short_term": ["action1", "action2"],
        "long_term": ["action1", "action2"]
    }},
    "success_metrics": ["metric1", "metric2"],
    "overall_viability_score": 0.85,
    "recommendation": "GO/NO-GO/PIVOT with reasoning"
}}

Provide ONLY the JSON response."""
            
            response = self.model.generate_content(prompt)
            report = self._parse_response(response.text)
            
            # Add metadata
            report["product_idea"] = product_idea
            report["generated_at"] = memory_bank.memories[-1].timestamp if memory_bank.memories else ""
            
            # Store in memory
            memory_bank.store(
                category="final_report",
                content=report,
                importance=1.0,
                metadata={"product_idea": product_idea}
            )
            
            logger.info(f"Final report aggregated successfully")
            return report
            
        except Exception as e:
            logger.error(f"Aggregation failed", error=str(e))
            return {"error": str(e), "agent": self.name}
    
    def _build_context(
        self,
        market_research: Dict,
        competitor_analysis: Dict,
        pricing_model: Dict,
        technical_feasibility: Dict,
        prototype: Dict
    ) -> str:
        """Build context from all agent outputs."""
        context_parts = [
            "# Research Data\n\n",
            "## Market Research:\n",
            json.dumps(market_research, indent=2),
            "\n\n## Competitor Analysis:\n",
            json.dumps(competitor_analysis, indent=2),
            "\n\n## Pricing Model:\n",
            json.dumps(pricing_model, indent=2),
            "\n\n## Technical Feasibility:\n",
            json.dumps(technical_feasibility, indent=2),
            "\n\n## Prototype & Landing Page:\n",
            json.dumps(prototype, indent=2)
        ]
        
        return "".join(context_parts)
    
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


aggregator_agent = AggregatorAgent()
