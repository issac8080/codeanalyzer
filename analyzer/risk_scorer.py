"""
Risk Scorer Module

Computes risk scores and classifications based on impact analysis results.
"""

from enum import Enum
from typing import Dict
from .impact_analyzer import ImpactReport


class RiskLevel(Enum):
    """Risk level classification for code changes."""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class RiskScore:
    """
    Represents a risk assessment for code changes.
    """
    
    def __init__(self, score: float, level: RiskLevel, factors: Dict[str, float]):
        """
        Initialize a risk score.
        
        Args:
            score: Numerical risk score (0-100)
            level: Risk level classification
            factors: Dictionary of contributing factors and their values
        """
        self.score = score
        self.level = level
        self.factors = factors
    
    def to_dict(self) -> Dict:
        """
        Convert risk score to dictionary format.
        
        Returns:
            Dictionary representation of the risk score
        """
        return {
            "score": round(self.score, 2),
            "level": self.level.value,
            "factors": self.factors
        }


class RiskScorer:
    """
    Calculates risk scores for code changes based on impact analysis.
    
    Uses heuristics based on:
    - Number of impacted files
    - Dependency depth
    - Ratio of impacted files to total codebase
    """
    
    # Thresholds for risk classification
    LOW_THRESHOLD = 25.0
    MEDIUM_THRESHOLD = 50.0
    HIGH_THRESHOLD = 75.0
    
    # Weights for different factors
    WEIGHT_IMPACT_COUNT = 0.4
    WEIGHT_DEPTH = 0.3
    WEIGHT_RATIO = 0.3
    
    def __init__(self, total_files: int):
        """
        Initialize the risk scorer.
        
        Args:
            total_files: Total number of files in the codebase
        """
        self.total_files = max(total_files, 1)  # Avoid division by zero
    
    def calculate_risk(self, report: ImpactReport) -> RiskScore:
        """
        Calculate risk score for the given impact report.
        
        Args:
            report: Impact analysis report
            
        Returns:
            RiskScore object with score, level, and contributing factors
        """
        # Factor 1: Impact count score (0-100)
        # More impacted files = higher risk
        impact_count = report.get_total_impacted_count()
        impact_count_score = min(100, (impact_count / self.total_files) * 200)
        
        # Factor 2: Dependency depth score (0-100)
        # Deeper dependencies = higher risk (changes propagate further)
        max_depth = report.max_depth
        depth_score = min(100, max_depth * 10)
        
        # Factor 3: Impact ratio score (0-100)
        # Higher percentage of codebase impacted = higher risk
        impact_ratio = impact_count / self.total_files if self.total_files > 0 else 0
        ratio_score = min(100, impact_ratio * 100)
        
        # Calculate weighted score
        total_score = (
            self.WEIGHT_IMPACT_COUNT * impact_count_score +
            self.WEIGHT_DEPTH * depth_score +
            self.WEIGHT_RATIO * ratio_score
        )
        
        # Determine risk level
        if total_score < self.LOW_THRESHOLD:
            level = RiskLevel.LOW
        elif total_score < self.MEDIUM_THRESHOLD:
            level = RiskLevel.MEDIUM
        elif total_score < self.HIGH_THRESHOLD:
            level = RiskLevel.HIGH
        else:
            level = RiskLevel.CRITICAL
        
        # Build factors dictionary
        factors = {
            "impacted_files": impact_count,
            "total_files": self.total_files,
            "impact_ratio": round(impact_ratio * 100, 2),
            "max_depth": max_depth,
            "impact_count_score": round(impact_count_score, 2),
            "depth_score": round(depth_score, 2),
            "ratio_score": round(ratio_score, 2)
        }
        
        return RiskScore(total_score, level, factors)
    
    @staticmethod
    def get_risk_description(level: RiskLevel) -> str:
        """
        Get a human-readable description of the risk level.
        
        Args:
            level: Risk level
            
        Returns:
            Description string
        """
        descriptions = {
            RiskLevel.LOW: "Low risk - Changes have minimal impact on the codebase",
            RiskLevel.MEDIUM: "Medium risk - Changes affect a moderate portion of the codebase",
            RiskLevel.HIGH: "High risk - Changes have significant impact across the codebase",
            RiskLevel.CRITICAL: "Critical risk - Changes affect a large portion of the codebase with deep dependencies"
        }
        return descriptions.get(level, "Unknown risk level")
