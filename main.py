from fastapi import FastAPI, HTTPException, status
from schemas import (
    BattingConsistencyInput,
    BattingConsistencyResponse,
    BattingConsistencyFinalInput,
    BattingConsistencyFinalResponse
)
from services import BattingConsistencyDerivedService, BattingConsistencyFinalService

app = FastAPI(
    title="Batting Consistency API",
    description="API with 2 endpoints: (1A) Derived Variables and (1B) Final Output",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

derived_service = BattingConsistencyDerivedService()
final_service = BattingConsistencyFinalService()


@app.get("/", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "service": "Batting Consistency API",
        "version": "1.0.0",
        "endpoints": [
            "/api/batting-consistency (1A - Derived Variables)",
            "/api/batting-consistency/final (1B - Final Output)"
        ]
    }


# ========================
# API 1A - Derived Variables Endpoint
# ========================
@app.post(
    "/api/batting-consistency",
    response_model=BattingConsistencyResponse,
    tags=["Batting Consistency 1A - Derived Variables"]
)
async def get_batting_consistency_derived(inputs: BattingConsistencyInput):
    """
    API 1A: Convert raw innings into derived variables for Batting Consistency.
    
    **3 Required Output Fields:**
    - mean_runs: Central scoring tendency
    - dispersion_or_standard_deviation: Volatility measure
    - failure_frequency: Poor outcome rate
    """
    try:
        result = derived_service.compute_derived_variables(inputs)
        return BattingConsistencyResponse(**result)
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Failed to compute consistency derived variables", "details": str(e)}
        )


# ========================
# API 1B - Final Output Endpoint
# ========================
@app.post(
    "/api/batting-consistency/final",
    response_model=BattingConsistencyFinalResponse,
    tags=["Batting Consistency 1B - Final Output"]
)
async def get_batting_consistency_final(inputs: BattingConsistencyFinalInput):
    """
    API 1B: Produce final Batting Consistency score from derived variables.
    
    **5 Required Output Fields:**
    - batting_consistency_index: Final score (0-100)
    - consistency_label: Stable/Playable/Unstable/Volatile
    - derived_variables_used: List of variables used
    - explanation: Contextual explanation
    - reliability_assessment: Trustworthiness assessment
    """
    try:
        result = await final_service.get_batting_consistency_final(inputs)
        return BattingConsistencyFinalResponse(**result)
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Failed to compute Batting Consistency Score", "details": str(e)}
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)