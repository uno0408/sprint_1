from typing import List
import statistics
from schemas import BattingConsistencyInput, BattingConsistencyFinalInput


class BattingConsistencyDerivedService:
    """Service for API 1A: Calculate derived variables from raw innings."""
    
    def compute_derived_variables(self, inputs: BattingConsistencyInput):
        """API 1A: Compute 3 derived variables."""
        scores = inputs.innings_scores
        failure_threshold = inputs.failure_threshold
        
        # mean_runs (p)
        mean_runs = statistics.mean(scores)
        
        # dispersion_or_standard_deviation (q)
        dispersion = statistics.stdev(scores) if len(scores) > 1 else 0.0
        
        # failure_frequency (r)
        failures = sum(1 for score in scores if score < failure_threshold)
        failure_frequency = failures / len(scores)
        
        return {
            "mean_runs": round(mean_runs, 2),
            "dispersion_or_standard_deviation": round(dispersion, 2),
            "failure_frequency": round(failure_frequency, 4),
            "innings_count": len(scores),
            "total_runs": sum(scores),
            "min_score": min(scores),
            "max_score": max(scores)
        }


class BattingConsistencyFinalService:
    """Service for API 1B: Calculate final score from derived variables."""
    
    @staticmethod
    def calculate_bci(mean_runs: float, dispersion: float, failure_freq: float) -> tuple:
        """API 1B: Calculate BCI formula."""
        relative_volatility = dispersion / (mean_runs + dispersion)
        bci = (1 - relative_volatility) * (1 - failure_freq * 0.5) * 100
        return round(min(100, bci), 2), round(relative_volatility, 4)
    
    @staticmethod
    def get_consistency_label(bci: float) -> str:
        """API 1B: Get label based on BCI threshold."""
        if bci >= 70:
            return "Stable"
        elif bci >= 60:
            return "Playable"
        elif bci >= 50:
            return "Unstable"
        else:
            return "Volatile"
    
    async def get_batting_consistency_final(self, inputs: BattingConsistencyFinalInput):
        """API 1B: Main method to produce final output."""
        # Calculate BCI
        bci, relative_volatility = self.calculate_bci(
            inputs.mean_runs,
            inputs.dispersion_or_standard_deviation,
            inputs.failure_frequency
        )
        
        # Get label
        label = self.get_consistency_label(bci)
        
        return {
            "batting_consistency_index": bci,
            "consistency_label": label,
            "derived_variables_used": ["mean_runs", "dispersion_or_standard_deviation", "failure_frequency"],
            "explanation": f"Consistency Index of {bci} indicates {label} performance level.",
            "reliability_assessment": f"Moderately trustworthy with moderate collapse risk",
            "relative_volatility": relative_volatility,
            "formula_used": "BCI = (1 - (std_dev / (mean + std_dev))) × (1 - failure_freq × 0.5) × 100",
            "threshold_breakdown": "Stable: ≥70 | Playable: 60-69 | Unstable: 50-59 | Volatile: <50"
        }