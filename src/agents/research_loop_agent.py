"""
Research Loop Agent for iterative research refinement.
Repeats research until quality threshold is met.
"""

import json
from typing import Any, Dict
import google.generativeai as genai

from ..config import settings, get_logger
from ..memory import memory_bank

logger = get_logger(__name__)


class ResearchRefinementLoopAgent:
    """
    Long-running loop agent that refines research iteratively.
    Continues until quality threshold is met or max iterations reached.
    """
    
    def __init__(self):
        self.name = "ResearchRefinementLoopAgent"
        self.model_name = settings.flash_model
        self.quality_threshold = settings.quality_threshold
        self.max_iterations = settings.max_loop_iterations
        
        genai.configure(api_key=settings.google_api_key)
        self.model = genai.GenerativeModel(
            model_name=self.model_name,
            generation_config={"temperature": 0.5, "max_output_tokens": 4096}
        )
        
        logger.info(f"Research Loop Agent initialized")
    
    async def refine_research(
        self,
        initial_research: Dict[str, Any],
        research_type: str = "market_research",
        **kwargs
    ) -> Dict[str, Any]:
        """
        Refine research through iterative improvement.
        
        Args:
            initial_research: Initial research results
            research_type: Type of research to refine
            
        Returns:
            Refined research results
        """
        logger.info(f"Starting research refinement loop", type=research_type)
        
        current_research = initial_research
        iteration = 0
        
        while iteration < self.max_iterations:
            iteration += 1
            logger.info(f"Refinement iteration {iteration}/{self.max_iterations}")
            
            # Evaluate quality
            quality_score = await self._evaluate_quality(current_research)
            
            logger.info(f"Quality score: {quality_score}")
            
            if quality_score >= self.quality_threshold:
                logger.info(f"Quality threshold met, stopping refinement")
                break
            
            # Refine research
            current_research = await self._refine(current_research, quality_score)
        
        # Add refinement metadata
        current_research["refinement_metadata"] = {
            "iterations": iteration,
            "final_quality_score": quality_score,
            "threshold_met": quality_score >= self.quality_threshold
        }
        
        logger.info(f"Research refinement completed", iterations=iteration)
        return current_research
    
    async def _evaluate_quality(self, research: Dict[str, Any]) -> float:
        """Evaluate research quality."""
        try:
            prompt = f"""Evaluate the quality of this research on a scale of 0.0 to 1.0.

Research Data:
{json.dumps(research, indent=2)}

Consider:
- Completeness of information
- Depth of analysis
- Actionability of insights
- Data accuracy and relevance

Respond with ONLY a number between 0.0 and 1.0."""
            
            response = self.model.generate_content(prompt)
            score_text = response.text.strip()
            
            # Extract number
            import re
            numbers = re.findall(r'0\.\d+|1\.0|0|1', score_text)
            if numbers:
                return float(numbers[0])
            
            return 0.5  # Default if parsing fails
            
        except Exception as e:
            logger.warning(f"Quality evaluation failed", error=str(e))
            return 0.5
    
    async def _refine(
        self,
        research: Dict[str, Any],
        current_quality: float
    ) -> Dict[str, Any]:
        """Refine research based on quality assessment."""
        try:
            prompt = f"""Improve this research to increase its quality (current: {current_quality}).

Current Research:
{json.dumps(research, indent=2)}

Enhance by:
- Adding more specific details
- Providing deeper insights
- Including actionable recommendations
- Filling any gaps in analysis

Return the improved research in the same JSON format, but enhanced.

Provide ONLY the JSON response."""
            
            response = self.model.generate_content(prompt)
            refined = self._parse_response(response.text)
            
            return refined if refined else research
            
        except Exception as e:
            logger.error(f"Refinement failed", error=str(e))
            return research
    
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
            return {}


research_loop_agent = ResearchRefinementLoopAgent()
