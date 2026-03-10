"""
File handling utilities
"""
import os
import uuid
import shutil
from pathlib import Path
from typing import Optional, Tuple
import logging
from fastapi import UploadFile

logger = logging.getLogger(__name__)

# Base directories
UPLOAD_DIR = Path("uploads")
RESULTS_DIR = Path("results")

# Create directories if they don't exist
UPLOAD_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)


class FileHandler:
    """Handle file uploads and storage"""
    
    ALLOWED_EXTENSIONS = {
        'pdf': ['.pdf'],
        'excel': ['.xlsx', '.xls'],
        'word': ['.docx', '.doc'],
        'image': ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']
    }
    
    @staticmethod
    def generate_job_id() -> str:
        """Generate unique job ID"""
        return str(uuid.uuid4())
    
    @staticmethod
    def get_file_type(filename: str) -> Optional[str]:
        """Determine file type from extension"""
        ext = Path(filename).suffix.lower()
        
        for file_type, extensions in FileHandler.ALLOWED_EXTENSIONS.items():
            if ext in extensions:
                return file_type
        
        return None
    
    @staticmethod
    async def save_upload_file(
        upload_file: UploadFile,
        job_id: str
    ) -> str:
        """
        Save uploaded file
        
        Args:
            upload_file: FastAPI UploadFile
            job_id: Unique job ID
            
        Returns:
            Path to saved file
        """
        # Create job directory
        job_dir = UPLOAD_DIR / job_id
        job_dir.mkdir(exist_ok=True)
        
        # Save file
        file_path = job_dir / upload_file.filename
        
        try:
            with open(file_path, 'wb') as f:
                content = await upload_file.read()
                f.write(content)
            
            logger.info(f"File saved: {file_path}")
            return str(file_path)
            
        except Exception as e:
            logger.error(f"Failed to save file: {str(e)}")
            raise
    
    @staticmethod
    def get_result_path(job_id: str, filename: str = "result.xlsx") -> str:
        """Get path for result file"""
        result_dir = RESULTS_DIR / job_id
        result_dir.mkdir(exist_ok=True)
        return str(result_dir / filename)
    
    @staticmethod
    def cleanup_job(job_id: str):
        """Clean up job files"""
        try:
            # Remove upload directory
            upload_path = UPLOAD_DIR / job_id
            if upload_path.exists():
                shutil.rmtree(upload_path)
            
            # Remove results directory
            result_path = RESULTS_DIR / job_id
            if result_path.exists():
                shutil.rmtree(result_path)
            
            logger.info(f"Cleaned up job: {job_id}")
            
        except Exception as e:
            logger.error(f"Cleanup failed for job {job_id}: {str(e)}")
    
    @staticmethod
    def validate_file(upload_file: UploadFile) -> Tuple[bool, str]:
        """
        Validate uploaded file
        
        Returns:
            (is_valid, message)
        """
        # Check file type
        file_type = FileHandler.get_file_type(upload_file.filename)
        if not file_type:
            return False, "Unsupported file type"
        
        # Check file size (max 50MB)
        MAX_SIZE = 50 * 1024 * 1024  # 50MB
        if hasattr(upload_file, 'size') and upload_file.size > MAX_SIZE:
            return False, "File too large (max 50MB)"
        
        return True, "Valid"
