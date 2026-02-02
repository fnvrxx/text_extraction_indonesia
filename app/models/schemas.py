"""
Pydantic models for request/response validation
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum


class FileType(str, Enum):
    PDF = "pdf"
    EXCEL = "excel"
    WORD = "word"
    IMAGE = "image"


class ProcessingOptions(BaseModel):
    """Options for document processing"""
    use_yolo: bool = Field(default=True, description="Use YOLO for layout analysis")
    enhance_images: bool = Field(default=True, description="Enhance low-light images")
    force_ocr: bool = Field(default=False, description="Force OCR even for text-based PDFs")
    use_both_ocr: bool = Field(default=False, description="Use both Tesseract and EasyOCR")


class UploadResponse(BaseModel):
    """Response after file upload"""
    success: bool
    job_id: str
    filename: str
    file_type: str
    message: str


class JobStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class StatusResponse(BaseModel):
    """Job status response"""
    job_id: str
    status: JobStatus
    progress: int = Field(ge=0, le=100)
    message: str
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class ExtractionResult(BaseModel):
    """Extraction result"""
    success: bool
    file_type: str
    total_pages: Optional[int] = None
    data: Dict[str, Any]
    processing_time: float
    error: Optional[str] = None


class ExportRequest(BaseModel):
    """Request to export data"""
    job_id: str
    include_metadata: bool = True
