"""
Search schemas for request/response validation.
"""
from pydantic import BaseModel, Field
from typing import Optional, List


class SearchRequest(BaseModel):
    """Schema for search request."""
    query: str = Field(..., min_length=1, max_length=500)
    max_results: Optional[int] = Field(default=10, ge=1, le=50)


class SearchResult(BaseModel):
    """Schema for a single search result."""
    title: str
    url: str
    snippet: str


class SearchResponse(BaseModel):
    """Schema for search response."""
    query: str
    results: List[SearchResult]
    total_results: int
