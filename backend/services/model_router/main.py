"""
Model Router Service - Intelligent model selection and routing.
"""
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any, Optional
import re
from datetime import datetime
import uuid

from backend.shared.config.settings import settings
from backend.shared.schemas.model import (
    ModelInfo, ModelRecommendationRequest, ModelRecommendationResponse
)
from backend.shared.database import get_db, ModelPerformance, init_db, close_db
from backend.shared.utils import redis_client, get_logger
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
import sqlalchemy as sa
from datetime import timedelta

# Initialize logger
logger = get_logger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Model Router Service",
    description="Intelligent model selection and routing",
    version="1.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Model configurations
MODELS = {
    "llama3.3-70b": {
        "display_name": "Llama 3.3 70B",
        "capabilities": ["general", "reasoning", "creative"],
        "max_tokens": 8192,
        "avg_response_time": 2.5,
        "priority": "high",
        "description": "High-quality general purpose model"
    },
    "codellama-34b": {
        "display_name": "Code Llama 34B",
        "capabilities": ["code", "debugging", "refactoring"],
        "max_tokens": 16384,
        "avg_response_time": 1.8,
        "priority": "high",
        "description": "Specialized for code generation and debugging"
    },
    "mistral-7b": {
        "display_name": "Mistral 7B",
        "capabilities": ["general", "fast"],
        "max_tokens": 8192,
        "avg_response_time": 0.8,
        "priority": "medium",
        "description": "Fast, balanced performance"
    },
    "mixtral-8x7b": {
        "display_name": "Mixtral 8x7B",
        "capabilities": ["general", "reasoning"],
        "max_tokens": 32768,
        "avg_response_time": 2.0,
        "priority": "high",
        "description": "Mixture of experts model with strong performance"
    },
    "phi-3": {
        "display_name": "Phi-3",
        "capabilities": ["fast", "general"],
        "max_tokens": 4096,
        "avg_response_time": 0.5,
        "priority": "medium",
        "description": "Lightweight model for quick responses"
    }
}


@app.on_event("startup")
async def startup():
    """Startup event handler."""
    logger.info("Starting Model Router Service")
    await redis_client.connect()
    await init_db()


@app.on_event("shutdown")
async def shutdown():
    """Shutdown event handler."""
    logger.info("Shutting down Model Router Service")
    await redis_client.disconnect()
    await close_db()


def classify_query(query: str) -> str:
    """
    Classify query type based on content.

    Args:
        query: User query

    Returns:
        str: Query classification
    """
    query_lower = query.lower()

    # Code-related keywords
    code_keywords = [
        "code", "function", "class", "debug", "error", "fix", "implement",
        "refactor", "python", "javascript", "java", "c++", "algorithm",
        "programming", "syntax", "compile", "runtime"
    ]

    # Creative keywords
    creative_keywords = [
        "story", "poem", "creative", "write", "compose", "imagine",
        "fiction", "narrative"
    ]

    # Analytical keywords
    analytical_keywords = [
        "analyze", "explain", "summarize", "compare", "evaluate",
        "assess", "review", "breakdown"
    ]

    # Count keyword matches
    code_score = sum(1 for kw in code_keywords if kw in query_lower)
    creative_score = sum(1 for kw in creative_keywords if kw in query_lower)
    analytical_score = sum(1 for kw in analytical_keywords if kw in query_lower)

    # Detect code patterns
    if re.search(r'```|`[\w]+`|\bdef\b|\bclass\b|\bfunction\b', query):
        code_score += 3

    # Determine classification
    if code_score > max(creative_score, analytical_score):
        return "code"
    elif creative_score > analytical_score:
        return "creative"
    elif analytical_score > 0:
        return "analytical"
    else:
        return "general"


def calculate_complexity(query: str) -> float:
    """
    Calculate query complexity score.

    Args:
        query: User query

    Returns:
        float: Complexity score (0-1)
    """
    # Factors contributing to complexity
    word_count = len(query.split())
    has_code = bool(re.search(r'```|`[\w]+`', query))
    has_multiple_questions = query.count('?') > 1
    sentence_count = len(re.split(r'[.!?]', query))

    # Calculate complexity score
    complexity = 0.0

    # Length factor
    if word_count > 100:
        complexity += 0.3
    elif word_count > 50:
        complexity += 0.2
    elif word_count > 20:
        complexity += 0.1

    # Code presence
    if has_code:
        complexity += 0.3

    # Multiple questions
    if has_multiple_questions:
        complexity += 0.2

    # Sentence complexity
    if sentence_count > 5:
        complexity += 0.2

    return min(complexity, 1.0)


async def get_model_performance_stats(
    model_name: str,
    query_type: str,
    db: AsyncSession
) -> Dict[str, float]:
    """
    Get model performance statistics.

    Args:
        model_name: Model name
        query_type: Query type
        db: Database session

    Returns:
        dict: Performance statistics
    """
    # Query recent performance data
    query = select(
        func.avg(ModelPerformance.response_time_ms).label("avg_response_time"),
        func.count(ModelPerformance.id).label("total_requests"),
        func.sum(func.cast(ModelPerformance.success, type_=sa.Integer)).label("successful_requests")
    ).where(
        ModelPerformance.model_name == model_name,
        ModelPerformance.query_type == query_type,
        ModelPerformance.timestamp >= datetime.utcnow() - timedelta(days=7)
    )

    result = await db.execute(query)
    stats = result.one_or_none()

    if not stats or not stats.total_requests:
        return {
            "avg_response_time": MODELS[model_name]["avg_response_time"],
            "success_rate": 1.0,
            "request_count": 0
        }

    return {
        "avg_response_time": float(stats.avg_response_time or 0) / 1000,
        "success_rate": float(stats.successful_requests or 0) / float(stats.total_requests),
        "request_count": stats.total_requests
    }


@app.get("/models", response_model=List[ModelInfo])
async def list_models():
    """
    List all available models.

    Returns:
        List[ModelInfo]: List of model information
    """
    models = []
    for name, config in MODELS.items():
        models.append(ModelInfo(
            name=name,
            display_name=config["display_name"],
            capabilities=config["capabilities"],
            max_tokens=config["max_tokens"],
            avg_response_time=config["avg_response_time"],
            priority=config["priority"],
            available=True,  # Could check actual availability
            description=config.get("description")
        ))

    return models


@app.get("/models/{model_name}", response_model=ModelInfo)
async def get_model_info(model_name: str):
    """
    Get information about a specific model.

    Args:
        model_name: Model name

    Returns:
        ModelInfo: Model information

    Raises:
        HTTPException: If model not found
    """
    if model_name not in MODELS:
        raise HTTPException(status_code=404, detail="Model not found")

    config = MODELS[model_name]
    return ModelInfo(
        name=model_name,
        display_name=config["display_name"],
        capabilities=config["capabilities"],
        max_tokens=config["max_tokens"],
        avg_response_time=config["avg_response_time"],
        priority=config["priority"],
        available=True,
        description=config.get("description")
    )


@app.post("/recommend", response_model=ModelRecommendationResponse)
async def recommend_model(
    request: ModelRecommendationRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Recommend the best model for a query.

    Args:
        request: Recommendation request
        db: Database session

    Returns:
        ModelRecommendationResponse: Model recommendation
    """
    query = request.query
    query_type = classify_query(query)
    complexity = calculate_complexity(query)

    logger.info(
        "model_recommendation_requested",
        query_type=query_type,
        complexity=complexity
    )

    # Score each model
    model_scores = {}

    for model_name, config in MODELS.items():
        score = 0.0

        # Capability match
        if query_type in config["capabilities"]:
            score += 0.4

        # Priority bonus
        if config["priority"] == "high":
            score += 0.2

        # Response time preference (faster is better for simple queries)
        if complexity < 0.5 and config["avg_response_time"] < 1.5:
            score += 0.2
        elif complexity >= 0.5 and config["avg_response_time"] < 3.0:
            score += 0.1

        # Token capacity for complex queries
        if complexity > 0.7 and config["max_tokens"] >= 16384:
            score += 0.1

        model_scores[model_name] = score

    # Sort models by score
    sorted_models = sorted(model_scores.items(), key=lambda x: x[1], reverse=True)
    recommended_model = sorted_models[0][0]
    alternatives = [m[0] for m in sorted_models[1:3]]

    # Generate reasoning
    reasoning = f"Selected {MODELS[recommended_model]['display_name']} based on query type '{query_type}' "
    reasoning += f"and complexity score {complexity:.2f}. "
    reasoning += f"This model specializes in: {', '.join(MODELS[recommended_model]['capabilities'])}."

    return ModelRecommendationResponse(
        recommended_model=recommended_model,
        confidence=sorted_models[0][1],
        reasoning=reasoning,
        alternatives=alternatives
    )


@app.post("/track-performance")
async def track_performance(
    model_name: str,
    query_type: str,
    response_time_ms: int,
    tokens_generated: Optional[int] = None,
    success: bool = True,
    db: AsyncSession = Depends(get_db)
):
    """
    Track model performance metrics.

    Args:
        model_name: Model name
        query_type: Query type
        response_time_ms: Response time in milliseconds
        tokens_generated: Number of tokens generated
        success: Whether the request was successful
        db: Database session

    Returns:
        dict: Success message
    """
    performance_record = ModelPerformance(
        model_name=model_name,
        query_type=query_type,
        response_time_ms=response_time_ms,
        tokens_generated=tokens_generated,
        success=success
    )

    db.add(performance_record)
    await db.commit()

    logger.info(
        "performance_tracked",
        model_name=model_name,
        query_type=query_type,
        response_time_ms=response_time_ms
    )

    return {"message": "Performance tracked successfully"}


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "model-router"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
