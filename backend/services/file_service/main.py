"""
File Service - Handle file uploads and processing.
"""
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import uuid
import os
from pathlib import Path
from typing import Optional
import aiofiles
from PIL import Image
import PyPDF2
import io

from backend.shared.config.settings import settings
from backend.shared.database import get_db, File as FileModel, init_db, close_db
from backend.shared.schemas.file import FileUploadResponse
from backend.shared.utils import get_logger

# Initialize logger
logger = get_logger(__name__)

# Create FastAPI app
app = FastAPI(
    title="File Service",
    description="File upload and processing service",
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

# File storage directory
UPLOAD_DIR = Path("/tmp/chatengine_uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@app.on_event("startup")
async def startup():
    """Startup event handler."""
    logger.info("Starting File Service")
    await init_db()


@app.on_event("shutdown")
async def shutdown():
    """Shutdown event handler."""
    logger.info("Shutting down File Service")
    await close_db()


def validate_file(file: UploadFile) -> None:
    """
    Validate uploaded file.

    Args:
        file: Uploaded file

    Raises:
        HTTPException: If file is invalid
    """
    # Check file type
    if file.content_type not in settings.ALLOWED_FILE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type {file.content_type} not allowed"
        )

    # Check file size (will be checked during upload)
    # Max size is enforced in settings


async def extract_text_from_pdf(file_path: Path) -> Optional[str]:
    """
    Extract text from PDF file.

    Args:
        file_path: Path to PDF file

    Returns:
        Optional[str]: Extracted text or None
    """
    try:
        with open(file_path, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
    except Exception as e:
        logger.error("pdf_extraction_failed", error=str(e))
        return None


async def process_image(file_path: Path) -> dict:
    """
    Process image file and extract metadata.

    Args:
        file_path: Path to image file

    Returns:
        dict: Image metadata
    """
    try:
        with Image.open(file_path) as img:
            return {
                "width": img.width,
                "height": img.height,
                "format": img.format,
                "mode": img.mode
            }
    except Exception as e:
        logger.error("image_processing_failed", error=str(e))
        return {}


@app.post("/upload", response_model=FileUploadResponse)
async def upload_file(
    user_id: str,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload and process a file.

    Args:
        user_id: User ID
        file: File to upload
        db: Database session

    Returns:
        FileUploadResponse: Uploaded file information
    """
    # Validate file
    validate_file(file)

    # Generate unique file ID and path
    file_id = uuid.uuid4()
    file_extension = Path(file.filename).suffix
    storage_filename = f"{file_id}{file_extension}"
    storage_path = UPLOAD_DIR / storage_filename

    # Read and save file
    try:
        file_size = 0
        async with aiofiles.open(storage_path, 'wb') as f:
            while chunk := await file.read(8192):  # Read in 8KB chunks
                file_size += len(chunk)

                # Check size limit
                if file_size > settings.MAX_UPLOAD_SIZE:
                    await aiofiles.os.remove(storage_path)
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail=f"File size exceeds maximum of {settings.MAX_UPLOAD_SIZE} bytes"
                    )

                await f.write(chunk)

    except Exception as e:
        logger.error("file_upload_failed", error=str(e))
        if storage_path.exists():
            await aiofiles.os.remove(storage_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="File upload failed"
        )

    # Process file based on type
    extracted_text = None
    metadata = {}

    if file.content_type == "application/pdf":
        extracted_text = await extract_text_from_pdf(storage_path)
        if extracted_text:
            metadata["has_text"] = True
            metadata["text_length"] = len(extracted_text)

    elif file.content_type.startswith("image/"):
        metadata = await process_image(storage_path)

    elif file.content_type in ["text/plain", "text/markdown"]:
        async with aiofiles.open(storage_path, 'r') as f:
            extracted_text = await f.read()

    # Save file record to database
    file_record = FileModel(
        id=file_id,
        user_id=uuid.UUID(user_id),
        filename=file.filename,
        file_type=file.content_type,
        file_size=file_size,
        storage_path=str(storage_path),
        extracted_text=extracted_text,
        metadata=metadata
    )

    db.add(file_record)
    await db.commit()
    await db.refresh(file_record)

    logger.info(
        "file_uploaded",
        file_id=str(file_id),
        filename=file.filename,
        size=file_size
    )

    return file_record


@app.get("/files/{file_id}", response_model=FileUploadResponse)
async def get_file_metadata(
    file_id: str,
    user_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get file metadata.

    Args:
        file_id: File ID
        user_id: User ID
        db: Database session

    Returns:
        FileUploadResponse: File metadata
    """
    query = select(FileModel).where(
        FileModel.id == uuid.UUID(file_id),
        FileModel.user_id == uuid.UUID(user_id)
    )

    result = await db.execute(query)
    file_record = result.scalar_one_or_none()

    if not file_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )

    return file_record


@app.get("/files/{file_id}/download")
async def download_file(
    file_id: str,
    user_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Download a file.

    Args:
        file_id: File ID
        user_id: User ID
        db: Database session

    Returns:
        File content
    """
    from fastapi.responses import FileResponse

    query = select(FileModel).where(
        FileModel.id == uuid.UUID(file_id),
        FileModel.user_id == uuid.UUID(user_id)
    )

    result = await db.execute(query)
    file_record = result.scalar_one_or_none()

    if not file_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )

    file_path = Path(file_record.storage_path)
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found on disk"
        )

    return FileResponse(
        path=file_path,
        filename=file_record.filename,
        media_type=file_record.file_type
    )


@app.delete("/files/{file_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_file(
    file_id: str,
    user_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a file.

    Args:
        file_id: File ID
        user_id: User ID
        db: Database session
    """
    query = select(FileModel).where(
        FileModel.id == uuid.UUID(file_id),
        FileModel.user_id == uuid.UUID(user_id)
    )

    result = await db.execute(query)
    file_record = result.scalar_one_or_none()

    if not file_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )

    # Delete file from disk
    file_path = Path(file_record.storage_path)
    if file_path.exists():
        await aiofiles.os.remove(file_path)

    # Delete database record
    await db.delete(file_record)
    await db.commit()

    logger.info("file_deleted", file_id=file_id)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "file-service",
        "upload_dir": str(UPLOAD_DIR)
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8006)
