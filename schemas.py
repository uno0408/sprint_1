try:
    from pydantic import BaseModel, Field
except Exception:  # pragma: no cover - fallback for environments without pydantic
    # Minimal fallbacks so the module can be imported in editors/environments
    class BaseModel:  # type: ignore
        def __init__(self, *args, **kwargs):
            pass

    def Field(default=..., **kwargs):  # type: ignore
        return default


# ========================
# API 1A - Input Schema (Derived Variables)
# ========================
class BattingConsistencyInput(BaseModel):
    """Primary input for API 1A: raw innings scores."""
    innings_scores: list[int] = Field(
        ..., 
        description="List of batting innings scores",
        min_items=3,
        max_items=100
    )
    failure_threshold: int = Field(
        default=20,
        description="Threshold for failure (scores below this count as failure)",
        ge=0,
        le=50
    )


# ========================
# API 1A - Output Schema (Derived Variables)
# ========================
class BattingConsistencyResponse(BaseModel):
    """Output for API 1A: 3 derived variables."""
    mean_runs: float = Field(..., description="Central scoring tendency")
    dispersion_or_standard_deviation: float = Field(..., description="Volatility measure")
    failure_frequency: float = Field(..., description="Poor outcome rate")
    innings_count: int = Field(..., description="Number of innings")
    total_runs: int = Field(..., description="Total runs across innings")
    min_score: int = Field(..., description="Minimum innings score")
    max_score: int = Field(..., description="Maximum innings score")
    
    class Config:
        json_schema_extra = {
            "example": {
                "mean_runs": 51.5,
                "dispersion_or_standard_deviation": 34.82,
                "failure_frequency": 0.2,
                "innings_count": 10,
                "total_runs": 515,
                "min_score": 0,
                "max_score": 117
            }
        }


# ========================
# API 1B - Input Schema (Final Output)
# ========================
class BattingConsistencyFinalInput(BaseModel):
    """Primary input for API 1B: derived variables from API 1A."""
    mean_runs: float = Field(..., ge=0, description="Central scoring tendency")
    dispersion_or_standard_deviation: float = Field(..., ge=0, description="Volatility measure")
    failure_frequency: float = Field(..., ge=0, le=1, description="Poor outcome rate")
    innings_count: int = Field(..., ge=1, description="Number of innings")
    sample_confidence: float = Field(
        default=0.7,
        description="Confidence in sample (0-1, higher = more reliable)",
        ge=0,
        le=1
    )


# ========================
# API 1B - Output Schema (Final Output)
# ========================
class BattingConsistencyFinalResponse(BaseModel):
    """Output for API 1B: Final score + label + explanation."""
    batting_consistency_index: float = Field(
        ..., 
        ge=0, 
        le=100,
        description="Final score (0-100, higher = more consistent)"
    )
    consistency_label: str = Field(
        ..., 
        description="Stable/Playable/Unstable/Volatile"
    )
    derived_variables_used: list[str] = Field(
        ..., 
        description="List of variables used"
    )
    explanation: str = Field(..., description="Contextual explanation")
    reliability_assessment: str = Field(
        ..., 
        description="Trustworthiness assessment"
    )
    relative_volatility: float = Field(..., description="dispersion ÷ mean")
    formula_used: str = Field(..., description="Formula used")
    threshold_breakdown: str = Field(..., description="Label thresholds")
    
    class Config:
        json_schema_extra = {
            "example": {
                "batting_consistency_index": 56.6,
                "consistency_label": "Unstable",
                "derived_variables_used": ["mean_runs", "dispersion_or_standard_deviation", "failure_frequency"],
                "explanation": "Consistency Index of 56.6 indicates Unstable performance level.",
                "reliability_assessment": "Moderately trustworthy with moderate collapse risk",
                "relative_volatility": 0.676,
                "formula_used": "BCI = (1 - (std_dev / (mean + std_dev))) × (1 - failure_freq × 0.5) × 100",
                "threshold_breakdown": "Stable: ≥70 | Playable: 60-69 | Unstable: 50-59 | Volatile: <50"
            }
        }