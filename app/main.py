"""
FastAPI Main Application
OCR + YOLO Document Extraction System
"""
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import logging
from pathlib import Path
import time
from typing import Dict
import json

from app.models.schemas import (
    UploadResponse,
    StatusResponse,
    JobStatus,
    ProcessingOptions,
    ExportRequest
)
from app.utils.file_handler import FileHandler
from app.services.pdf_processor import PDFProcessor
from app.services.excel_processor import ExcelProcessor
from app.services.word_processor import WordProcessor
from app.services.export_service import ExportService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="OCR + YOLO Document Extraction API",
    description="Extract data from PDF, Excel, and Word documents with OCR and YOLO",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
file_handler = FileHandler()
pdf_processor = PDFProcessor()
excel_processor = ExcelProcessor()
word_processor = WordProcessor()
export_service = ExportService()

# In-memory job storage (in production, use Redis or database)
jobs: Dict[str, Dict] = {}


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "OCR + YOLO Document Extraction API",
        "version": "1.0.0",
        "endpoints": {
            "upload": "/api/upload",
            "process": "/api/process/{job_id}",
            "status": "/api/status/{job_id}",
            "download": "/api/download/{job_id}",
            "health": "/health"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.get("/api/jobs")
async def list_jobs():
    """List all jobs (debug endpoint)"""
    return {
        "total_jobs": len(jobs),
        "jobs": [
            {
                "job_id": job_id,
                "filename": job.get('filename'),
                "status": job.get('status'),
                "progress": job.get('progress'),
                "error": job.get('error')
            }
            for job_id, job in jobs.items()
        ]
    }


@app.post("/api/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    """
    Upload a document file
    
    Supported formats: PDF, Excel (.xlsx, .xls), Word (.docx)
    """
    logger.info(f"Upload request received: {file.filename}")
    
    # Validate file
    is_valid, message = file_handler.validate_file(file)
    if not is_valid:
        raise HTTPException(status_code=400, detail=message)
    
    # Generate job ID
    job_id = file_handler.generate_job_id()
    
    try:
        # Save file
        file_path = await file_handler.save_upload_file(file, job_id)
        file_type = file_handler.get_file_type(file.filename)
        
        # Create job record
        jobs[job_id] = {
            'job_id': job_id,
            'filename': file.filename,
            'file_path': file_path,
            'file_type': file_type,
            'status': JobStatus.PENDING,
            'progress': 0,
            'result': None,
            'error': None
        }
        
        logger.info(f"File uploaded successfully: {job_id}")
        
        return UploadResponse(
            success=True,
            job_id=job_id,
            filename=file.filename,
            file_type=file_type,
            message="File uploaded successfully"
        )
        
    except Exception as e:
        logger.error(f"Upload failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


async def process_document(job_id: str, options: ProcessingOptions):
    """Background task to process document"""
    try:
        job = jobs[job_id]
        job['status'] = JobStatus.PROCESSING
        job['progress'] = 10
        
        file_path = job['file_path']
        file_type = job['file_type']
        
        logger.info(f"Processing job {job_id}: {file_type}")
        
        start_time = time.time()
        
        # Process based on file type
        if file_type == 'pdf':
            job['progress'] = 30
            result = pdf_processor.process_pdf(
                file_path,
                force_ocr=options.force_ocr,
                use_yolo=options.use_yolo,
                enhance_images=options.enhance_images
            )
        elif file_type == 'excel':
            job['progress'] = 30
            result = excel_processor.process_excel(file_path)
        elif file_type == 'word':
            job['progress'] = 30
            result = word_processor.process_word(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
        
        job['progress'] = 70
        
        # Export to Excel
        output_path = file_handler.get_result_path(job_id)
        export_result = export_service.export_to_excel(result, output_path)
        
        job['progress'] = 90
        
        processing_time = time.time() - start_time
        
        # Update job
        job['status'] = JobStatus.COMPLETED
        job['progress'] = 100
        job['result'] = {
            'success': result.get('success', False),
            'file_type': file_type,
            'processing_time': processing_time,
            'output_path': output_path,
            'export_success': export_result.get('success', False)
        }
        
        logger.info(f"Job {job_id} completed in {processing_time:.2f}s")
        
    except Exception as e:
        logger.error(f"Job {job_id} failed: {str(e)}")
        job['status'] = JobStatus.FAILED
        job['error'] = str(e)


@app.post("/api/process/{job_id}")
async def process_job(
    job_id: str,
    background_tasks: BackgroundTasks,
    options: ProcessingOptions = ProcessingOptions()
):
    """
    Start processing a uploaded document
    
    Options:
    - use_yolo: Use YOLO for layout analysis (default: true)
    - enhance_images: Enhance low-light images (default: true)
    - force_ocr: Force OCR even for text-based PDFs (default: false)
    - use_both_ocr: Use both Tesseract and EasyOCR (default: false)
    """
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    
    if job['status'] != JobStatus.PENDING:
        raise HTTPException(status_code=400, detail="Job already processed or processing")
    
    # Start background processing
    background_tasks.add_task(process_document, job_id, options)
    
    return {
        "message": "Processing started",
        "job_id": job_id
    }


@app.get("/api/status/{job_id}", response_model=StatusResponse)
async def get_status(job_id: str):
    """Get processing status for a job"""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    
    return StatusResponse(
        job_id=job_id,
        status=job['status'],
        progress=job['progress'],
        message=f"Status: {job['status'].value}",
        result=job.get('result'),
        error=job.get('error')
    )


@app.get("/api/download/{job_id}")
async def download_result(job_id: str):
    """Download extracted data as Excel file"""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    
    if job['status'] != JobStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Job not completed yet")
    
    if not job.get('result') or not job['result'].get('output_path'):
        raise HTTPException(status_code=404, detail="Result file not found")
    
    output_path = job['result']['output_path']
    
    if not Path(output_path).exists():
        raise HTTPException(status_code=404, detail="Result file not found")
    
    return FileResponse(
        output_path,
        media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        filename=f"extracted_data_{job_id}.xlsx"
    )


@app.delete("/api/job/{job_id}")
async def delete_job(job_id: str):
    """Delete a job and clean up files"""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Clean up files
    file_handler.cleanup_job(job_id)
    
    # Remove from jobs
    del jobs[job_id]
    
    return {"message": "Job deleted successfully"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
