"""
Multi-Agent Orchestrator with parallel and sequential execution.
Coordinates all agents with observability and error handling.
"""

import asyncio
import time
from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime

from .config import settings, get_logger
from .agents import (
    market_research_agent,
    competitor_analysis_agent,
    pricing_model_agent,
    technical_feasibility_agent,
    prototype_builder_agent,
    aggregator_agent,
    research_loop_agent
)
from .memory import memory_bank, session_service

logger = get_logger(__name__)


@dataclass
class OrchestrationMetrics:
    """Metrics for orchestration run."""
    total_duration_seconds: float
    agents_executed: int
    parallel_tasks: int
    sequential_tasks: int
    errors: int
    success: bool


class MultiAgentOrchestrator:
    """
    Orchestrates multi-agent workflow with parallel and sequential execution.
    Implements observability, error handling, and retry logic.
    """
    
    def __init__(self):
        self.name = "MultiAgentOrchestrator"
        self.metrics_counter = 0
        
        logger.info(f"Orchestrator initialized")
    
    async def execute_research_workflow(
        self,
        product_idea: str,
        session_id: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Execute complete research workflow.
        
        Workflow:
        1. Parallel: Market Research, Competitor Analysis, Trend Analysis
        2. Sequential: Pricing Model (depends on market data)
        3. Parallel: Technical Feasibility, Prototype Building
        4. Sequential: Aggregation (combines all outputs)
        5. Optional: Research Loop for refinement
        
        Args:
            product_idea: Product idea to research
            session_id: Optional session ID for state management
            **kwargs: Additional parameters
            
        Returns:
            Complete research results with final report
        """
        start_time = time.time()
        self.metrics_counter += 1
        
        logger.info(
            f"Starting research workflow",
            product=product_idea,
            session_id=session_id
        )
        
        # Create session if not provided
        if not session_id:
            session_id = session_service.create_session(
                metadata={"product_idea": product_idea}
            )
        
        results = {
            "product_idea": product_idea,
            "session_id": session_id,
            "started_at": datetime.now().isoformat()
        }
        
        errors = []
        
        try:
            # Phase 1: Parallel Research (Market + Competitor)
            logger.info("Phase 1: Parallel market and competitor research")
            
            market_task = market_research_agent.research(product_idea)
            competitor_task = competitor_analysis_agent.analyze(product_idea)
            
            market_research, competitor_analysis = await asyncio.gather(
                market_task,
                competitor_task,
                return_exceptions=True
            )
            
            # Handle exceptions
            if isinstance(market_research, Exception):
                logger.error(f"Market research failed", error=str(market_research))
                errors.append(str(market_research))
                market_research = {"error": str(market_research)}
            
            if isinstance(competitor_analysis, Exception):
                logger.error(f"Competitor analysis failed", error=str(competitor_analysis))
                errors.append(str(competitor_analysis))
                competitor_analysis = {"error": str(competitor_analysis)}
            
            results["market_research"] = market_research
            results["competitor_analysis"] = competitor_analysis
            
            # Update session state
            session_service.update_session_state(
                session_id,
                {
                    "phase": "market_research_complete",
                    "market_research": market_research,
                    "competitor_analysis": competitor_analysis
                }
            )
            
            # Phase 2: Pricing Model (sequential, depends on market data)
            logger.info("Phase 2: Pricing model generation")
            
            pricing_model = await pricing_model_agent.generate_pricing(
                product_idea=product_idea,
                product_type=kwargs.get("product_type", "SaaS"),
                target_market=kwargs.get("target_market", "SMB")
            )
            
            results["pricing_model"] = pricing_model
            
            # Phase 3: Parallel Technical + Prototype
            logger.info("Phase 3: Parallel technical feasibility and prototype")
            
            technical_task = technical_feasibility_agent.assess(product_idea)
            prototype_task = prototype_builder_agent.build_prototype(product_idea)
            
            technical_feasibility, prototype = await asyncio.gather(
                technical_task,
                prototype_task,
                return_exceptions=True
            )
            
            if isinstance(technical_feasibility, Exception):
                logger.error(f"Technical assessment failed", error=str(technical_feasibility))
                errors.append(str(technical_feasibility))
                technical_feasibility = {"error": str(technical_feasibility)}
            
            if isinstance(prototype, Exception):
                logger.error(f"Prototype building failed", error=str(prototype))
                errors.append(str(prototype))
                prototype = {"error": str(prototype)}
            
            results["technical_feasibility"] = technical_feasibility
            results["prototype"] = prototype
            
            # Update session
            session_service.update_session_state(
                session_id,
                {
                    "phase": "analysis_complete",
                    "pricing_model": pricing_model,
                    "technical_feasibility": technical_feasibility,
                    "prototype": prototype
                }
            )
            
            # Phase 4: Aggregation (sequential, combines all)
            logger.info("Phase 4: Final report aggregation")
            
            final_report = await aggregator_agent.aggregate(
                product_idea=product_idea,
                market_research=market_research,
                competitor_analysis=competitor_analysis,
                pricing_model=pricing_model,
                technical_feasibility=technical_feasibility,
                prototype=prototype
            )
            
            results["final_report"] = final_report
            
            # Optional Phase 5: Research Loop Refinement
            if kwargs.get("enable_refinement", False):
                logger.info("Phase 5: Research refinement loop")
                
                refined_market = await research_loop_agent.refine_research(
                    initial_research=market_research,
                    research_type="market_research"
                )
                
                results["refined_market_research"] = refined_market
            
            # Calculate metrics
            duration = time.time() - start_time
            
            metrics = OrchestrationMetrics(
                total_duration_seconds=duration,
                agents_executed=7 if kwargs.get("enable_refinement") else 6,
                parallel_tasks=4,  # 2 in phase 1, 2 in phase 3
                sequential_tasks=2,  # Pricing + Aggregation
                errors=len(errors),
                success=len(errors) == 0
            )
            
            results["metrics"] = {
                "duration_seconds": metrics.total_duration_seconds,
                "agents_executed": metrics.agents_executed,
                "parallel_tasks": metrics.parallel_tasks,
                "sequential_tasks": metrics.sequential_tasks,
                "errors": metrics.errors,
                "success": metrics.success
            }
            
            results["completed_at"] = datetime.now().isoformat()
            
            # Update final session state
            session_service.update_session_state(
                session_id,
                {
                    "phase": "complete",
                    "final_report": final_report,
                    "metrics": results["metrics"]
                }
            )
            
            logger.info(
                f"Research workflow completed",
                duration=duration,
                success=metrics.success
            )
            
            return results
            
        except Exception as e:
            logger.error(f"Orchestration failed", error=str(e))
            
            results["error"] = str(e)
            results["completed_at"] = datetime.now().isoformat()
            results["success"] = False
            
            return results
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get orchestration metrics."""
        return {
            "total_runs": self.metrics_counter,
            "active_sessions": session_service.get_active_sessions_count(),
            "memory_stats": memory_bank.get_stats()
        }


# Create singleton instance
orchestrator = MultiAgentOrchestrator()
