"""
Main CLI entry point for the AI Product Research system.
Allows direct execution of research workflow from command line.
"""

import asyncio
import json
import sys
from typing import Optional

from .config import settings, get_logger, validate_config
from .orchestrator import orchestrator

logger = get_logger(__name__)


async def run_research(
    product_idea: str,
    product_type: str = "SaaS",
    target_market: str = "SMB",
    enable_refinement: bool = False,
    output_file: Optional[str] = None
) -> None:
    """
    Run complete research workflow.
    
    Args:
        product_idea: Product idea to research
        product_type: Type of product (SaaS, mobile app, etc.)
        target_market: Target market (enterprise, SMB, consumer)
        enable_refinement: Enable research loop refinement
        output_file: Optional file to save results
    """
    print(f"\n{'='*60}")
    print(f"AI Product Research & Prototype Builder")
    print(f"{'='*60}\n")
    print(f"Product Idea: {product_idea}")
    print(f"Product Type: {product_type}")
    print(f"Target Market: {target_market}")
    print(f"Refinement: {'Enabled' if enable_refinement else 'Disabled'}")
    print(f"\n{'='*60}\n")
    
    logger.info(f"Starting research", product=product_idea)
    
    try:
        # Execute workflow
        results = await orchestrator.execute_research_workflow(
            product_idea=product_idea,
            product_type=product_type,
            target_market=target_market,
            enable_refinement=enable_refinement
        )
        
        # Display results
        print("\n" + "="*60)
        print("RESEARCH COMPLETED")
        print("="*60 + "\n")
        
        if "final_report" in results:
            final_report = results["final_report"]
            
            print(f"Executive Summary:")
            print(f"{final_report.get('executive_summary', 'N/A')}\n")
            
            print(f"Overall Viability Score: {final_report.get('overall_viability_score', 'N/A')}")
            print(f"Recommendation: {final_report.get('recommendation', 'N/A')}\n")
            
            if "metrics" in results:
                metrics = results["metrics"]
                print(f"Execution Time: {metrics['duration_seconds']:.2f}s")
                print(f"Agents Executed: {metrics['agents_executed']}")
                print(f"Success: {metrics['success']}\n")
        
        # Save to file if requested
        if output_file:
            with open(output_file, 'w') as f:
                json.dump(results, f, indent=2)
            print(f"Results saved to: {output_file}\n")
        
        # Display metrics
        orchestrator_metrics = orchestrator.get_metrics()
        print(f"Orchestrator Metrics:")
        print(f"  Total Runs: {orchestrator_metrics['total_runs']}")
        print(f"  Active Sessions: {orchestrator_metrics['active_sessions']}")
        print(f"  Memory Items: {orchestrator_metrics['memory_stats']['total_memories']}\n")
        
        logger.info(f"Research completed successfully")
        
    except Exception as e:
        logger.error(f"Research failed", error=str(e))
        print(f"\nERROR: {str(e)}\n")
        sys.exit(1)


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="AI Product Research & Prototype Builder"
    )
    parser.add_argument(
        "product_idea",
        type=str,
        help="Product idea to research"
    )
    parser.add_argument(
        "--product-type",
        type=str,
        default="SaaS",
        help="Product type (SaaS, mobile app, web app, etc.)"
    )
    parser.add_argument(
        "--target-market",
        type=str,
        default="SMB",
        help="Target market (enterprise, SMB, consumer, niche)"
    )
    parser.add_argument(
        "--enable-refinement",
        action="store_true",
        help="Enable research loop refinement"
    )
    parser.add_argument(
        "--output",
        type=str,
        help="Output file for results (JSON)"
    )
    
    args = parser.parse_args()
    
    # Validate configuration
    try:
        validate_config()
    except ValueError as e:
        print(f"Configuration Error: {e}")
        print("\nPlease set GOOGLE_API_KEY in .env file or environment variables.")
        sys.exit(1)
    
    # Run research
    asyncio.run(run_research(
        product_idea=args.product_idea,
        product_type=args.product_type,
        target_market=args.target_market,
        enable_refinement=args.enable_refinement,
        output_file=args.output
    ))


if __name__ == "__main__":
    main()
