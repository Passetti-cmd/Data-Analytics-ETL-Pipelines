"""
Pydantic schemas for data extraction validation.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class MonetaryValue(BaseModel):
    """Schema for monetary value extraction."""
    value: str = Field(..., description="The extracted monetary value (formatted)")
    original_value: Optional[str] = Field(None, description="Original unformatted value")
    numeric_value: Optional[float] = Field(None, description="Numeric value for calculations")
    currency: str = Field(..., description="Currency code (USD, BRL, EUR, GBP)")
    raw_match: str = Field(..., description="Original matched string")
    is_valid: Optional[bool] = Field(True, description="Whether the value is valid")


class ExtractionResult(BaseModel):
    """Schema for complete extraction result."""
    dates: List[str] = Field(default_factory=list, description="List of extracted dates")
    monetary_values: List[MonetaryValue] = Field(default_factory=list, description="List of extracted monetary values")
    names: List[str] = Field(default_factory=list, description="List of extracted names")
    extraction_timestamp: str = Field(..., description="ISO timestamp of extraction")
    detected_locale: Optional[str] = Field(None, description="Detected locale code (pt, en, de, fr, es)")
    locale_language: Optional[str] = Field(None, description="Detected language name")
    total_matches: Dict[str, int] = Field(..., description="Count of matches per category")
    statistics: Optional[Dict[str, Any]] = Field(None, description="Statistical analysis of extracted data")
    
    class Config:
        json_schema_extra = {
            "example": {
                "dates": ["01/01/2024", "15-03-2024"],
                "monetary_values": [
                    {"value": "1234.56", "currency": "USD", "raw_match": "$ 1234.56"},
                    {"value": "5000,00", "currency": "BRL", "raw_match": "R$ 5000,00"}
                ],
                "names": ["John Smith", "Maria Silva"],
                "extraction_timestamp": "2024-01-15T10:30:00",
                "total_matches": {
                    "dates": 2,
                    "monetary_values": 2,
                    "names": 2
                }
            }
        }


class JobStatus(BaseModel):
    """Schema for job status response."""
    job_id: str = Field(..., description="Unique job identifier")
    status: str = Field(..., description="Job status: pending, processing, completed, failed")
    created_at: str = Field(..., description="Job creation timestamp")
    updated_at: Optional[str] = Field(None, description="Last update timestamp")
    result: Optional[ExtractionResult] = Field(None, description="Extraction result if completed")
    error: Optional[str] = Field(None, description="Error message if failed")
    
    class Config:
        json_schema_extra = {
            "example": {
                "job_id": "550e8400-e29b-41d4-a716-446655440000",
                "status": "completed",
                "created_at": "2024-01-15T10:00:00",
                "updated_at": "2024-01-15T10:00:05",
                "result": {
                    "dates": ["01/01/2024"],
                    "monetary_values": [],
                    "names": ["John Doe"],
                    "extraction_timestamp": "2024-01-15T10:00:05",
                    "total_matches": {"dates": 1, "monetary_values": 0, "names": 1}
                },
                "error": None
            }
        }


class JobCreateResponse(BaseModel):
    """Schema for job creation response."""
    job_id: str = Field(..., description="Unique job identifier")
    status: str = Field(..., description="Initial job status")
    message: str = Field(..., description="Status message")
    
    class Config:
        json_schema_extra = {
            "example": {
                "job_id": "550e8400-e29b-41d4-a716-446655440000",
                "status": "pending",
                "message": "Job created successfully. Processing in background."
            }
        }

