"""
File schemas for request/response validation.
"""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID


class FileBase(BaseModel):
    """Base file schema."""
    filename: str


class FileUploadResponse(FileBase):
    """Schema for file upload response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    file_type: str
    file_size: int
    storage_path: str
    extracted_text: Optional[str] = None
    metadata: Dict[str, Any] = {}
    created_at: datetime


class FileMetadata(BaseModel):
    """Schema for file metadata."""
    width: Optional[int] = None
    height: Optional[int] = None
    pages: Optional[int] = None
    format: Optional[str] = None
