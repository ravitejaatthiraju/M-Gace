from pydantic import BaseModel
from typing import List, Dict, Optional

class AnalysisResult(BaseModel):
    credibility_score: float
    classification: str
    heatmaps: List[str]
    explanation: str
    legal_report_url: str
    breakdown: Dict[str, float]
    metadata_anomalies: List[str]

class HealthCheck(BaseModel):
    status: str
