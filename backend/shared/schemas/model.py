"""
Model schemas for request/response validation.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class ModelInfo(BaseModel):
    """Schema for model information."""
    name: str
    display_name: str
    capabilities: List[str]
    max_tokens: int
    avg_response_time: float
    priority: str
    available: bool = True
    description: Optional[str] = None


class ModelRecommendationRequest(BaseModel):
    """Schema for model recommendation request."""
    query: str
    conversation_history: Optional[List[Dict[str, str]]] = []


class ModelRecommendationResponse(BaseModel):
    """Schema for model recommendation response."""
    recommended_model: str
    confidence: float
    reasoning: str
    alternatives: List[str] = []
