"""
Prototype Builder Agent powered by Gemini 2.0 Flash.
Generates landing page copy and UI structure recommendations.
"""

import json
from typing import Any, Dict
import google.generativeai as genai

from ..config import settings, get_logger
from ..memory import memory_bank

logger = get_logger(__name__)


class PrototypeBuilderAgent:
    """Generates landing page copy and UI/UX recommendations."""
    
    def __init__(self):
        self.name = "PrototypeBuilderAgent"
        self.model_name = settings.flash_model
        
        genai.configure(api_key=settings.google_api_key)
        self.model = genai.GenerativeModel(
            model_name=self.model_name,
            generation_config={"temperature": 0.8, "max_output_tokens": 8192}
        )
        
        logger.info(f"Prototype Builder Agent initialized")
    
    async def build_prototype(self, product_idea: str, **kwargs) -> Dict[str, Any]:
        """Generate prototype landing page and UI structure."""
        logger.info(f"Building prototype", product=product_idea)
        
        try:
            prompt = f"""Create a landing page prototype for: {product_idea}

Provide comprehensive landing page content and UI structure in JSON format:
{{
    "landing_page": {{
        "hero_section": {{
            "headline": "Compelling headline",
            "subheadline": "Supporting subheadline",
            "cta_primary": "Primary CTA text",
            "cta_secondary": "Secondary CTA text"
        }},
        "value_propositions": [
            {{
                "title": "Value prop title",
                "description": "Description",
                "icon_suggestion": "icon name"
            }}
        ],
        "features": [
            {{
                "title": "Feature title",
                "description": "Feature description",
                "benefit": "User benefit"
            }}
        ],
        "social_proof": {{
            "testimonial_template": "Testimonial text template",
            "stats": ["stat1", "stat2"],
            "trust_badges": ["badge1", "badge2"]
        }},
        "pricing_section": {{
            "headline": "Pricing headline",
            "description": "Pricing description"
        }},
        "faq": [
            {{
                "question": "FAQ question",
                "answer": "FAQ answer"
            }}
        ]
    }},
    "ui_structure": {{
        "layout": "recommended layout type",
        "color_scheme": {{
            "primary": "#hexcode",
            "secondary": "#hexcode",
            "accent": "#hexcode"
        }},
        "typography": {{
            "heading_font": "Font name",
            "body_font": "Font name"
        }},
        "components": ["component1", "component2"],
        "user_flow": ["step1", "step2", "step3"]
    }},
    "copywriting_guidelines": ["guideline1", "guideline2"],
    "conversion_optimization": ["tip1", "tip2"]
}}

Provide ONLY the JSON response."""
            
            response = self.model.generate_content(prompt)
            report = self._parse_response(response.text)
            
            # Store in memory
            memory_bank.store(
                category="prototype",
                content=report,
                importance=0.75,
                metadata={"product_idea": product_idea}
            )
            
            logger.info(f"Prototype built")
            return report
            
        except Exception as e:
            logger.error(f"Prototype building failed", error=str(e))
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


prototype_builder_agent = PrototypeBuilderAgent()
