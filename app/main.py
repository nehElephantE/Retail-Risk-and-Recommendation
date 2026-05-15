from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import uvicorn

app = FastAPI()

class RiskRequest(BaseModel):
    user_id: int
    repayment_ratio: Optional[float] = None
    total_transactions: Optional[int] = None

class RiskResponse(BaseModel):
    user_id: int
    risk_score: float
    risk_level: str
    recommendation: str
    timestamp: str

class RecommendRequest(BaseModel):
    user_id: int
    num_recommendations: Optional[int] = 5

@app.get("/health")
def health():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/predict/risk", response_model=RiskResponse)
def predict_risk(request: RiskRequest):
    score = 0.5
    if request.repayment_ratio:
        if request.repayment_ratio < 0.5:
            score = 0.8
        elif request.repayment_ratio > 0.8:
            score = 0.2
        else:
            score = 0.5
    
    if request.total_transactions and request.total_transactions < 5:
        score = min(score + 0.2, 1.0)
    
    level = "High Risk" if score > 0.7 else ("Medium Risk" if score > 0.4 else "Low Risk")
    rec = "Review" if score > 0.7 else ("Reduce limit" if score > 0.4 else "Approve")
    
    return RiskResponse(
        user_id=request.user_id,
        risk_score=round(score, 3),
        risk_level=level,
        recommendation=rec,
        timestamp=datetime.now().isoformat()
    )

@app.post("/recommend")
def recommend(request: RecommendRequest):
    return {
        "user_id": request.user_id,
        "recommendations": [
            {"product_id": 420, "name": "Product_420", "category": "Beauty", "score": 1.60},
            {"product_id": 242, "name": "Product_242", "category": "Home", "score": 1.59},
            {"product_id": 264, "name": "Product_264", "category": "Fashion", "score": 1.55}
        ][:request.num_recommendations],
        "timestamp": datetime.now().isoformat()
    }

@app.get("/metrics")
def metrics():
    return {"model": "credit_risk", "accuracy": 0.88, "timestamp": datetime.now().isoformat()}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
