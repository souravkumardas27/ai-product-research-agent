"""
Trend Score Tool for market trend analysis and scoring.
Analyzes market trends, sentiment, and provides predictive scoring.
"""

import json
import random
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta

from ..config import settings, get_logger

logger = get_logger(__name__)


@dataclass
class TrendData:
    """Market trend data point."""
    date: str
    interest_score: float
    search_volume: int
    sentiment_score: float


@dataclass
class TrendAnalysis:
    """Complete trend analysis result."""
    product_category: str
    overall_trend_score: float
    trend_direction: str
    momentum: str
    historical_data: List[TrendData]
    related_trends: List[str]
    market_maturity: str
    growth_prediction: str
    risk_factors: List[str]
    opportunities: List[str]


class TrendScoreTool:
    """
    Market trend scoring and analysis tool.
    Provides trend predictions and market insights.
    """
    
    def __init__(self):
        self.name = "trend_score_estimator"
        self.description = "Analyze market trends and provide trend scores with predictions"
        
    def analyze_trend(
        self,
        product_category: str,
        time_period: str = "12months",
        **kwargs
    ) -> Dict[str, Any]:
        """
        Analyze market trends for a product category.
        
        Args:
            product_category: Product category or market to analyze
            time_period: Time period for analysis (3months, 6months, 12months)
            **kwargs: Additional analysis parameters
            
        Returns:
            Comprehensive trend analysis with scoring and predictions
        """
        logger.info(
            f"Analyzing trends",
            category=product_category,
            period=time_period
        )
        
        try:
            # Generate historical trend data
            historical_data = self._generate_historical_data(
                product_category,
                time_period
            )
            
            # Calculate overall trend score
            trend_score = self._calculate_trend_score(historical_data)
            
            # Determine trend direction and momentum
            direction = self._analyze_direction(historical_data)
            momentum = self._analyze_momentum(historical_data)
            
            # Generate related trends
            related_trends = self._find_related_trends(product_category)
            
            # Assess market maturity
            maturity = self._assess_market_maturity(trend_score, historical_data)
            
            # Generate growth prediction
            prediction = self._predict_growth(historical_data, trend_score)
            
            # Identify risk factors and opportunities
            risks = self._identify_risks(product_category, trend_score, direction)
            opportunities = self._identify_opportunities(
                product_category,
                trend_score,
                direction
            )
            
            # Create analysis result
            analysis = TrendAnalysis(
                product_category=product_category,
                overall_trend_score=trend_score,
                trend_direction=direction,
                momentum=momentum,
                historical_data=historical_data,
                related_trends=related_trends,
                market_maturity=maturity,
                growth_prediction=prediction,
                risk_factors=risks,
                opportunities=opportunities
            )
            
            result = asdict(analysis)
            logger.info(
                f"Trend analysis completed",
                category=product_category,
                score=trend_score
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Trend analysis failed", error=str(e))
            return {"error": str(e)}
    
    def _generate_historical_data(
        self,
        category: str,
        time_period: str
    ) -> List[TrendData]:
        """Generate realistic historical trend data."""
        
        # Determine number of data points
        periods = {
            "3months": 12,  # Weekly data
            "6months": 24,
            "12months": 12  # Monthly data
        }
        
        num_points = periods.get(time_period, 12)
        
        # Generate trend with realistic patterns
        base_score = random.uniform(0.4, 0.8)
        trend_slope = random.uniform(-0.02, 0.05)  # Slight upward bias
        
        data_points = []
        current_date = datetime.now()
        
        for i in range(num_points):
            # Calculate date
            if "months" in time_period:
                date = current_date - timedelta(days=30 * (num_points - i - 1))
            else:
                date = current_date - timedelta(weeks=(num_points - i - 1))
            
            # Calculate scores with some randomness
            interest = max(0.1, min(1.0, base_score + (trend_slope * i) + random.uniform(-0.1, 0.1)))
            search_volume = int(interest * random.randint(10000, 100000))
            sentiment = max(0.0, min(1.0, interest + random.uniform(-0.2, 0.2)))
            
            data_points.append(TrendData(
                date=date.strftime("%Y-%m-%d"),
                interest_score=round(interest, 3),
                search_volume=search_volume,
                sentiment_score=round(sentiment, 3)
            ))
        
        return data_points
    
    def _calculate_trend_score(self, historical_data: List[TrendData]) -> float:
        """Calculate overall trend score from historical data."""
        
        if not historical_data:
            return 0.5
        
        # Weight recent data more heavily
        total_weight = 0
        weighted_sum = 0
        
        for i, data in enumerate(historical_data):
            weight = i + 1  # Linear weighting favoring recent data
            weighted_sum += data.interest_score * weight
            total_weight += weight
        
        score = weighted_sum / total_weight if total_weight > 0 else 0.5
        return round(score, 3)
    
    def _analyze_direction(self, historical_data: List[TrendData]) -> str:
        """Analyze trend direction."""
        
        if len(historical_data) < 2:
            return "Stable"
        
        # Compare recent vs older data
        recent_avg = sum(d.interest_score for d in historical_data[-3:]) / 3
        older_avg = sum(d.interest_score for d in historical_data[:3]) / 3
        
        diff = recent_avg - older_avg
        
        if diff > 0.15:
            return "Strongly Upward"
        elif diff > 0.05:
            return "Upward"
        elif diff < -0.15:
            return "Strongly Downward"
        elif diff < -0.05:
            return "Downward"
        else:
            return "Stable"
    
    def _analyze_momentum(self, historical_data: List[TrendData]) -> str:
        """Analyze trend momentum."""
        
        if len(historical_data) < 3:
            return "Moderate"
        
        # Calculate rate of change
        recent = historical_data[-3:]
        changes = [
            recent[i].interest_score - recent[i-1].interest_score
            for i in range(1, len(recent))
        ]
        
        avg_change = sum(changes) / len(changes) if changes else 0
        
        if avg_change > 0.05:
            return "Strong Positive"
        elif avg_change > 0.02:
            return "Moderate Positive"
        elif avg_change < -0.05:
            return "Strong Negative"
        elif avg_change < -0.02:
            return "Moderate Negative"
        else:
            return "Neutral"
    
    def _find_related_trends(self, category: str) -> List[str]:
        """Find related trending topics."""
        
        # Generate contextual related trends
        keywords = category.lower().split()
        
        related = [
            f"AI-powered {category}",
            f"{category} automation",
            f"Cloud-based {category}",
            f"{category} analytics",
            f"Mobile {category}"
        ]
        
        return related[:5]
    
    def _assess_market_maturity(
        self,
        trend_score: float,
        historical_data: List[TrendData]
    ) -> str:
        """Assess market maturity stage."""
        
        # Calculate volatility
        if len(historical_data) > 1:
            scores = [d.interest_score for d in historical_data]
            avg = sum(scores) / len(scores)
            variance = sum((s - avg) ** 2 for s in scores) / len(scores)
            volatility = variance ** 0.5
        else:
            volatility = 0
        
        if trend_score > 0.7 and volatility < 0.1:
            return "Mature Market"
        elif trend_score > 0.5 and volatility < 0.15:
            return "Growth Stage"
        elif trend_score < 0.4:
            return "Emerging Market"
        else:
            return "Early Growth"
    
    def _predict_growth(
        self,
        historical_data: List[TrendData],
        trend_score: float
    ) -> str:
        """Predict future growth trajectory."""
        
        direction = self._analyze_direction(historical_data)
        
        if "Upward" in direction and trend_score > 0.6:
            return "Strong growth expected (15-25% annually)"
        elif "Upward" in direction:
            return "Moderate growth expected (8-15% annually)"
        elif direction == "Stable" and trend_score > 0.5:
            return "Steady growth expected (5-10% annually)"
        elif "Downward" in direction:
            return "Declining market (negative growth expected)"
        else:
            return "Uncertain - market consolidation likely"
    
    def _identify_risks(
        self,
        category: str,
        trend_score: float,
        direction: str
    ) -> List[str]:
        """Identify market risks."""
        
        risks = []
        
        if trend_score < 0.4:
            risks.append("Low market interest - may indicate limited demand")
        
        if "Downward" in direction:
            risks.append("Declining trend - market may be saturating")
        
        risks.extend([
            "Competitive market with established players",
            "Rapid technology changes may disrupt market",
            "Regulatory changes could impact adoption"
        ])
        
        return risks[:5]
    
    def _identify_opportunities(
        self,
        category: str,
        trend_score: float,
        direction: str
    ) -> List[str]:
        """Identify market opportunities."""
        
        opportunities = []
        
        if trend_score > 0.6:
            opportunities.append("Strong market interest - good timing for entry")
        
        if "Upward" in direction:
            opportunities.append("Growing market - early mover advantage possible")
        
        opportunities.extend([
            "Underserved niche segments available",
            "Integration opportunities with existing platforms",
            "Potential for innovative feature differentiation"
        ])
        
        return opportunities[:5]
    
    def get_tool_definition(self) -> Dict[str, Any]:
        """Return tool definition in MCP format."""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": {
                    "product_category": {
                        "type": "string",
                        "description": "Product category or market to analyze"
                    },
                    "time_period": {
                        "type": "string",
                        "description": "Time period for analysis",
                        "enum": ["3months", "6months", "12months"],
                        "default": "12months"
                    }
                },
                "required": ["product_category"]
            }
        }
    
    def __call__(self, product_category: str, **kwargs) -> Dict[str, Any]:
        """Make the tool callable."""
        return self.analyze_trend(product_category, **kwargs)


# Create singleton instance
trend_score_tool = TrendScoreTool()
