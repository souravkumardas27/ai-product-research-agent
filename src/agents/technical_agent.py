"""
Technical Feasibility Agent powered by Gemini 2.0 Flash.
Assesses engineering feasibility and technology stack.
"""

import json
from typing import Any, Dict
import google.generativeai as genai

from ..config import settings, get_logger
from ..memory import memory_bank

logger = get_logger(__name__)


class TechnicalFeasibilityAgent:
    """Assesses technical feasibility and provides tech recommendations."""
    
    def __init__(self):
        self.name = "TechnicalFeasibilityAgent"
        self.model_name = settings.flash_model
        
        genai.configure(api_key=settings.google_api_key)
        self.model = genai.GenerativeModel(
            model_name=self.model_name,
            generation_config={"temperature": 0.4, "max_output_tokens": 8192}
        )
        
        logger.info(f"Technical Feasibility Agent initialized")
    
    async def assess(self, product_idea: str, **kwargs) -> Dict[str, Any]:
        """Assess technical feasibility of a product idea."""
        logger.info(f"Assessing technical feasibility", product=product_idea)
        
        try:
            prompt = f"""Assess the technical feasibility of this product idea: {product_idea}

Provide a comprehensive technical analysis in JSON format:
{{
    "feasibility_score": 0.85,
    "complexity_level": "medium",
    "recommended_tech_stack": {{
        "frontend": ["React", "Next.js"],
        "backend": ["Node.js", "Python"],
        "database": ["PostgreSQL", "Redis"],
        "infrastructure": ["AWS", "Docker"],
        "ai_ml": ["OpenAI API", "TensorFlow"]
    }},
    "development_phases": [
        {{
            "phase": "MVP",
            "duration_weeks": 8,
            "key_features": ["feature1", "feature2"],
            "team_size": 3
        }}
    ],
    "technical_challenges": [
        {{
            "challenge": "challenge description",
            "severity": "high/medium/low",
            "mitigation": "mitigation strategy"
        }}
    ],
    "scalability_considerations": ["consideration1", "consideration2"],
    "security_requirements": ["requirement1", "requirement2"],
    "integration_requirements": ["integration1", "integration2"],
    "estimated_development_time": "3-6 months",
    "team_requirements": {{
        "frontend_devs": 2,
        "backend_devs": 2,
        "designers": 1,
        "devops": 1
    }},
    "recommendations": ["recommendation1", "recommendation2"]
}}

Provide ONLY the JSON response."""
            
            response = self.model.generate_content(prompt)
            report = self._parse_response(response.text)
            
            # Store in memory
            memory_bank.store(
                category="technical_feasibility",
                content=report,
                importance=0.85,
                metadata={"product_idea": product_idea}
            )
            
            logger.info(f"Technical assessment completed")
            return report
            
        except Exception as e:
            logger.error(f"Technical assessment failed", error=str(e))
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


technical_feasibility_agent = TechnicalFeasibilityAgent()
