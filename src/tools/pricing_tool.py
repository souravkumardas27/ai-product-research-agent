"""
Pricing Calculator Tool for cost estimation and pricing model generation.
Provides comprehensive pricing analysis with margins and recommendations.
"""

import json
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, asdict
from enum import Enum

from ..config import settings, get_logger

logger = get_logger(__name__)


class PricingModel(str, Enum):
    """Supported pricing models."""
    FREEMIUM = "freemium"
    SUBSCRIPTION = "subscription"
    ONE_TIME = "one_time"
    USAGE_BASED = "usage_based"
    TIERED = "tiered"


@dataclass
class CostBreakdown:
    """Detailed cost breakdown."""
    development: float
    infrastructure: float
    marketing: float
    support: float
    operations: float
    total: float


@dataclass
class PricingTier:
    """Pricing tier definition."""
    name: str
    price: float
    features: List[str]
    target_segment: str
    estimated_conversion: float


@dataclass
class PricingAnalysis:
    """Complete pricing analysis result."""
    recommended_model: str
    cost_breakdown: CostBreakdown
    pricing_tiers: List[PricingTier]
    target_margin: float
    break_even_users: int
    competitive_position: str
    recommendations: List[str]


class PricingCalculatorTool:
    """
    Pricing calculator and model generator.
    Analyzes costs and generates optimal pricing strategies.
    """
    
    def __init__(self):
        self.name = "pricing_calculator"
        self.description = "Calculate costs, pricing models, and profit margins for products"
        
    def calculate_pricing(
        self,
        product_type: str,
        target_market: str,
        development_cost: Optional[float] = None,
        monthly_users: Optional[int] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Calculate comprehensive pricing model.
        
        Args:
            product_type: Type of product (SaaS, mobile app, etc.)
            target_market: Target market segment
            development_cost: Estimated development cost
            monthly_users: Expected monthly active users
            **kwargs: Additional parameters
            
        Returns:
            Complete pricing analysis with recommendations
        """
        logger.info(
            f"Calculating pricing",
            product_type=product_type,
            target_market=target_market
        )
        
        try:
            # Estimate costs if not provided
            if development_cost is None:
                development_cost = self._estimate_development_cost(product_type)
            
            if monthly_users is None:
                monthly_users = self._estimate_user_base(target_market)
            
            # Calculate cost breakdown
            costs = self._calculate_costs(development_cost, monthly_users)
            
            # Generate pricing tiers
            tiers = self._generate_pricing_tiers(
                product_type,
                target_market,
                costs
            )
            
            # Calculate margins and break-even
            target_margin = 0.70  # 70% target margin
            break_even = self._calculate_break_even(costs, tiers, monthly_users)
            
            # Generate recommendations
            recommendations = self._generate_recommendations(
                product_type,
                target_market,
                costs,
                tiers
            )
            
            # Determine competitive position
            competitive_position = self._analyze_competitive_position(
                tiers,
                target_market
            )
            
            # Create analysis result
            analysis = PricingAnalysis(
                recommended_model=self._recommend_model(product_type),
                cost_breakdown=costs,
                pricing_tiers=tiers,
                target_margin=target_margin,
                break_even_users=break_even,
                competitive_position=competitive_position,
                recommendations=recommendations
            )
            
            result = asdict(analysis)
            logger.info(f"Pricing calculation completed", model=analysis.recommended_model)
            
            return result
            
        except Exception as e:
            logger.error(f"Pricing calculation failed", error=str(e))
            return {"error": str(e)}
    
    def _estimate_development_cost(self, product_type: str) -> float:
        """Estimate development cost based on product type."""
        cost_ranges = {
            "saas": 50000,
            "mobile_app": 30000,
            "web_app": 25000,
            "api": 20000,
            "marketplace": 75000,
            "default": 40000
        }
        
        return cost_ranges.get(product_type.lower().replace(" ", "_"), cost_ranges["default"])
    
    def _estimate_user_base(self, target_market: str) -> int:
        """Estimate potential user base."""
        market_sizes = {
            "enterprise": 500,
            "smb": 2000,
            "consumer": 10000,
            "niche": 1000,
            "default": 5000
        }
        
        return market_sizes.get(target_market.lower(), market_sizes["default"])
    
    def _calculate_costs(
        self,
        development_cost: float,
        monthly_users: int
    ) -> CostBreakdown:
        """Calculate detailed cost breakdown."""
        
        # Monthly operational costs
        infrastructure = monthly_users * 0.5  # $0.50 per user
        marketing = development_cost * 0.15 / 12  # 15% of dev cost annually
        support = monthly_users * 2  # $2 per user for support
        operations = 5000  # Fixed operational costs
        
        # Total monthly costs
        monthly_total = infrastructure + marketing + support + operations
        
        return CostBreakdown(
            development=development_cost,
            infrastructure=infrastructure,
            marketing=marketing,
            support=support,
            operations=operations,
            total=monthly_total
        )
    
    def _generate_pricing_tiers(
        self,
        product_type: str,
        target_market: str,
        costs: CostBreakdown
    ) -> List[PricingTier]:
        """Generate pricing tiers based on costs and market."""
        
        # Calculate base price from costs (with margin)
        base_monthly_cost_per_user = costs.total / 100  # Assume 100 users baseline
        base_price = base_monthly_cost_per_user * 3  # 3x markup
        
        tiers = [
            PricingTier(
                name="Starter",
                price=round(base_price * 0.5, 2),
                features=[
                    "Core features",
                    "Email support",
                    "Up to 5 users",
                    "Basic analytics"
                ],
                target_segment="Small teams & individuals",
                estimated_conversion=0.15
            ),
            PricingTier(
                name="Professional",
                price=round(base_price * 1.5, 2),
                features=[
                    "All Starter features",
                    "Priority support",
                    "Up to 25 users",
                    "Advanced analytics",
                    "API access",
                    "Custom integrations"
                ],
                target_segment="Growing businesses",
                estimated_conversion=0.10
            ),
            PricingTier(
                name="Enterprise",
                price=round(base_price * 4, 2),
                features=[
                    "All Professional features",
                    "24/7 dedicated support",
                    "Unlimited users",
                    "Custom features",
                    "SLA guarantee",
                    "White-label options",
                    "On-premise deployment"
                ],
                target_segment="Large organizations",
                estimated_conversion=0.05
            )
        ]
        
        return tiers
    
    def _calculate_break_even(
        self,
        costs: CostBreakdown,
        tiers: List[PricingTier],
        monthly_users: int
    ) -> int:
        """Calculate break-even point in users."""
        
        # Average revenue per user (weighted by conversion)
        total_conversion = sum(tier.estimated_conversion for tier in tiers)
        avg_revenue = sum(
            tier.price * tier.estimated_conversion / total_conversion
            for tier in tiers
        )
        
        # Break-even users
        if avg_revenue > 0:
            break_even = int(costs.total / avg_revenue)
        else:
            break_even = 0
        
        return break_even
    
    def _recommend_model(self, product_type: str) -> str:
        """Recommend pricing model based on product type."""
        
        recommendations = {
            "saas": PricingModel.SUBSCRIPTION.value,
            "mobile_app": PricingModel.FREEMIUM.value,
            "web_app": PricingModel.TIERED.value,
            "api": PricingModel.USAGE_BASED.value,
            "marketplace": PricingModel.TIERED.value
        }
        
        return recommendations.get(
            product_type.lower().replace(" ", "_"),
            PricingModel.SUBSCRIPTION.value
        )
    
    def _analyze_competitive_position(
        self,
        tiers: List[PricingTier],
        target_market: str
    ) -> str:
        """Analyze competitive pricing position."""
        
        mid_tier_price = tiers[1].price if len(tiers) > 1 else tiers[0].price
        
        if mid_tier_price < 20:
            return "Budget-friendly positioning"
        elif mid_tier_price < 50:
            return "Mid-market competitive pricing"
        elif mid_tier_price < 100:
            return "Premium positioning"
        else:
            return "Enterprise premium pricing"
    
    def _generate_recommendations(
        self,
        product_type: str,
        target_market: str,
        costs: CostBreakdown,
        tiers: List[PricingTier]
    ) -> List[str]:
        """Generate pricing strategy recommendations."""
        
        recommendations = [
            f"Implement {self._recommend_model(product_type)} pricing model for optimal conversion",
            "Offer annual billing with 20% discount to improve cash flow",
            "Consider free trial period (14-30 days) to reduce friction",
            "Monitor competitor pricing and adjust quarterly",
            "Implement usage-based upsells for enterprise tier"
        ]
        
        # Add specific recommendations based on costs
        if costs.total > 10000:
            recommendations.append(
                "High operational costs detected - focus on enterprise sales for better margins"
            )
        
        return recommendations
    
    def get_tool_definition(self) -> Dict[str, Any]:
        """Return tool definition in MCP format."""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": {
                    "product_type": {
                        "type": "string",
                        "description": "Type of product (SaaS, mobile app, web app, etc.)"
                    },
                    "target_market": {
                        "type": "string",
                        "description": "Target market segment (enterprise, SMB, consumer, etc.)"
                    },
                    "development_cost": {
                        "type": "number",
                        "description": "Estimated development cost (optional)"
                    },
                    "monthly_users": {
                        "type": "integer",
                        "description": "Expected monthly active users (optional)"
                    }
                },
                "required": ["product_type", "target_market"]
            }
        }
    
    def __call__(self, product_type: str, target_market: str, **kwargs) -> Dict[str, Any]:
        """Make the tool callable."""
        return self.calculate_pricing(product_type, target_market, **kwargs)


# Create singleton instance
pricing_calculator_tool = PricingCalculatorTool()
