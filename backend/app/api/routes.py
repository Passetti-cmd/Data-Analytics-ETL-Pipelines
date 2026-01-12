"""
FastAPI routes for the Intelligence Log Extractor API.
"""

from fastapi import APIRouter, UploadFile, File, BackgroundTasks, HTTPException, status, Form, Query
from fastapi.responses import JSONResponse
from typing import Optional

from app.core.extractor import DataExtractor
from app.core.storage import storage

# Global extractor instance (auto-detects locale)
extractor = DataExtractor()
from app.schemas.extraction import (
    JobStatus,
    JobCreateResponse,
    ExtractionResult
)

router = APIRouter(prefix="/api/v1", tags=["extraction"])

# Initialize extractor
extractor = DataExtractor()


async def process_extraction(job_id: str, file_content: str) -> None:
    """
    Background task to process file extraction.
    
    Args:
        job_id: The job ID
        file_content: The file content as string
    """
    try:
        # Update status to processing
        storage.update_job_status(job_id, "processing")
        
        # Create extractor with locale if provided
        if locale:
            extractor_instance = DataExtractor(locale=locale)
        else:
            extractor_instance = extractor
        
        # Perform extraction
        result = extractor_instance.extract_all(file_content, locale=locale)
        
        # Update job with result
        storage.update_job_status(job_id, "completed", result=result)
        
    except Exception as e:
        # Update job with error
        storage.update_job_status(
            job_id, 
            "failed", 
            error=f"Extraction failed: {str(e)}"
        )


@router.post(
    "/upload",
    response_model=JobCreateResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Upload file for extraction",
    description="Upload a text file to extract dates, monetary values, and names. Returns immediately with a job ID. Supports multiple languages (PT, EN, DE, FR, ES)."
)
async def upload_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(..., description="Text file to process"),
    locale: Optional[str] = Form(None, description="Optional locale override (pt, en, de, fr, es). If not provided, auto-detects.")
) -> JobCreateResponse:
    """
    Upload a file for asynchronous extraction.
    
    Args:
        background_tasks: FastAPI background tasks
        file: The uploaded file
        
    Returns:
        Job creation response with job ID
    """
    # Validate file type
    if not file.content_type or not file.content_type.startswith('text/'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only text files are supported"
        )
    
    # Read file content
    try:
        content = await file.read()
        file_content = content.decode('utf-8')
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be UTF-8 encoded text"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error reading file: {str(e)}"
        )
    
    # Create job
    job_id = storage.create_job()
    
    # Add background task with locale
    background_tasks.add_task(process_extraction, job_id, file_content, locale)
    
    return JobCreateResponse(
        job_id=job_id,
        status="pending",
        message="Job created successfully. Processing in background."
    )


@router.get(
    "/job/{job_id}",
    response_model=JobStatus,
    summary="Get job status",
    description="Retrieve the status and result of an extraction job"
)
async def get_job_status(job_id: str) -> JobStatus:
    """
    Get the status of an extraction job.
    
    Args:
        job_id: The job ID
        
    Returns:
        Job status with result if available
    """
    job = storage.get_job(job_id)
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found"
        )
    
    # Convert result to Pydantic model if available
    result = None
    if job.get('result'):
        result = ExtractionResult(**job['result'])
    
    return JobStatus(
        job_id=job['job_id'],
        status=job['status'],
        created_at=job['created_at'],
        updated_at=job.get('updated_at'),
        result=result,
        error=job.get('error')
    )


@router.post(
    "/extract",
    response_model=ExtractionResult,
    summary="Extract data from text (synchronous)",
    description="Extract dates, monetary values, and names from provided text. Returns result immediately. Supports multiple languages (PT, EN, DE, FR, ES)."
)
async def extract_text(
    text: str = Form(..., description="Text content to extract from"),
    locale: Optional[str] = Form(None, description="Optional locale override (pt, en, de, fr, es). If not provided, auto-detects.")
) -> ExtractionResult:
    """
    Synchronously extract data from text content.
    
    Args:
        text: The text content as form data
        
    Returns:
        Extraction result
    """
    try:
        # Create extractor with locale if provided
        if locale:
            extractor_instance = DataExtractor(locale=locale)
        else:
            extractor_instance = extractor
        
        result = extractor_instance.extract_all(text, locale=locale)
        return ExtractionResult(**result)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Extraction failed: {str(e)}"
        )


@router.get(
    "/health",
    summary="Health check",
    description="Check if the API is running"
)
async def health_check() -> dict:
    """
    Health check endpoint.
    
    Returns:
        Health status
    """
    return {
        "status": "healthy",
        "service": "Intelligence Log Extractor",
        "version": "1.0.0"
    }

