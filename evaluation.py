"""
Evaluation script for testing agent performance and quality.
Runs benchmark tests and generates quality metrics.
"""

import asyncio
import json
import time
from typing import Dict, List, Any

from src.config import settings, get_logger, validate_config
from src.orchestrator import orchestrator

logger = get_logger(__name__)


class AgentEvaluator:
    """Evaluates agent performance and output quality."""
    
    def __init__(self):
        self.test_cases = [
            {
                "product_idea": "AI-powered task management app for remote teams",
                "product_type": "SaaS",
                "target_market": "SMB"
            },
            {
                "product_idea": "Mobile fitness tracking app with personalized coaching",
                "product_type": "mobile_app",
                "target_market": "consumer"
            },
            {
                "product_idea": "B2B API for real-time data analytics",
                "product_type": "api",
                "target_market": "enterprise"
            }
        ]
    
    async def run_evaluation(self) -> Dict[str, Any]:
        """Run complete evaluation suite."""
        print("\n" + "="*60)
        print("AI PRODUCT AGENT EVALUATION")
        print("="*60 + "\n")
        
        results = {
            "total_tests": len(self.test_cases),
            "passed": 0,
            "failed": 0,
            "test_results": [],
            "performance_metrics": {}
        }
        
        total_duration = 0
        
        for i, test_case in enumerate(self.test_cases, 1):
            print(f"\nTest {i}/{len(self.test_cases)}: {test_case['product_idea']}")
            print("-" * 60)
            
            start_time = time.time()
            
            try:
                # Run research workflow
                result = await orchestrator.execute_research_workflow(**test_case)
                
                duration = time.time() - start_time
                total_duration += duration
                
                # Evaluate result
                evaluation = self._evaluate_result(result)
                
                test_result = {
                    "test_case": test_case,
                    "duration_seconds": duration,
                    "evaluation": evaluation,
                    "passed": evaluation["overall_score"] >= 0.7
                }
                
                results["test_results"].append(test_result)
                
                if test_result["passed"]:
                    results["passed"] += 1
                    print(f"✓ PASSED (Score: {evaluation['overall_score']:.2f})")
                else:
                    results["failed"] += 1
                    print(f"✗ FAILED (Score: {evaluation['overall_score']:.2f})")
                
                print(f"Duration: {duration:.2f}s")
                
            except Exception as e:
                logger.error(f"Test failed", error=str(e))
                results["failed"] += 1
                results["test_results"].append({
                    "test_case": test_case,
                    "error": str(e),
                    "passed": False
                })
                print(f"✗ ERROR: {str(e)}")
        
        # Calculate performance metrics
        results["performance_metrics"] = {
            "average_duration": total_duration / len(self.test_cases),
            "total_duration": total_duration,
            "success_rate": results["passed"] / results["total_tests"]
        }
        
        # Print summary
        print("\n" + "="*60)
        print("EVALUATION SUMMARY")
        print("="*60)
        print(f"Total Tests: {results['total_tests']}")
        print(f"Passed: {results['passed']}")
        print(f"Failed: {results['failed']}")
        print(f"Success Rate: {results['performance_metrics']['success_rate']:.1%}")
        print(f"Average Duration: {results['performance_metrics']['average_duration']:.2f}s")
        print("="*60 + "\n")
        
        return results
    
    def _evaluate_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate research result quality."""
        scores = {
            "completeness": 0.0,
            "structure": 0.0,
            "depth": 0.0,
            "actionability": 0.0
        }
        
        # Check completeness
        required_sections = [
            "market_research",
            "competitor_analysis",
            "pricing_model",
            "technical_feasibility",
            "prototype",
            "final_report"
        ]
        
        present_sections = sum(1 for section in required_sections if section in result)
        scores["completeness"] = present_sections / len(required_sections)
        
        # Check structure
        if "final_report" in result:
            final_report = result["final_report"]
            expected_keys = [
                "executive_summary",
                "market_opportunity",
                "competitive_analysis",
                "business_model",
                "technical_strategy"
            ]
            present_keys = sum(1 for key in expected_keys if key in final_report)
            scores["structure"] = present_keys / len(expected_keys)
        
        # Check depth (based on content length)
        if "final_report" in result:
            content_length = len(json.dumps(result["final_report"]))
            scores["depth"] = min(1.0, content_length / 5000)  # Expect ~5000 chars
        
        # Check actionability (presence of recommendations)
        if "final_report" in result:
            final_report = result["final_report"]
            has_recommendations = "recommendations" in final_report
            has_score = "overall_viability_score" in final_report
            scores["actionability"] = (has_recommendations + has_score) / 2
        
        # Calculate overall score
        overall_score = sum(scores.values()) / len(scores)
        
        return {
            "scores": scores,
            "overall_score": overall_score
        }
    
    def save_results(self, results: Dict[str, Any], filename: str = "evaluation_results.json"):
        """Save evaluation results to file."""
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\nResults saved to {filename}")


async def main():
    """Main evaluation entry point."""
    try:
        validate_config()
    except ValueError as e:
        print(f"Configuration Error: {e}")
        return
    
    evaluator = AgentEvaluator()
    results = await evaluator.run_evaluation()
    evaluator.save_results(results)


if __name__ == "__main__":
    asyncio.run(main())
