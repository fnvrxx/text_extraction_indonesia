"""
PDF Processor with OCR support for scanned documents
"""
import cv2
import numpy as np
from pdf2image import convert_from_path
import pdfplumber
from typing import List, Dict, Optional
import logging
from pathlib import Path

from .ocr_service import OCRService
from .yolo_service import YOLOService

logger = logging.getLogger(__name__)


class PDFProcessor:
    """Process PDF files with OCR and layout analysis"""
    
    def __init__(self):
        self.ocr_service = OCRService()
        self.yolo_service = YOLOService()
    
    def is_text_based_pdf(self, pdf_path: str) -> bool:
        """Check if PDF contains extractable text"""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                # Check first few pages
                for page in pdf.pages[:3]:
                    text = page.extract_text()
                    if text and len(text.strip()) > 50:
                        return True
            return False
        except Exception as e:
            logger.warning(f"Error checking PDF type: {str(e)}")
            return False
    
    def extract_text_based(self, pdf_path: str) -> Dict:
        """Extract text from text-based PDF"""
        logger.info(f"Extracting text from text-based PDF: {pdf_path}")
        
        pages_data = []
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for i, page in enumerate(pdf.pages):
                    # Extract text
                    text = page.extract_text() or ""
                    
                    # Extract tables
                    tables = page.extract_tables()
                    
                    page_data = {
                        'page_number': i + 1,
                        'text': text,
                        'tables': tables,
                        'method': 'text_extraction'
                    }
                    
                    pages_data.append(page_data)
            
            logger.info(f"Extracted {len(pages_data)} pages from text-based PDF")
            
            return {
                'success': True,
                'pdf_type': 'text_based',
                'total_pages': len(pages_data),
                'pages': pages_data
            }
            
        except Exception as e:
            logger.error(f"Text extraction failed: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def extract_scanned(
        self,
        pdf_path: str,
        use_yolo: bool = True,
        enhance_images: bool = True
    ) -> Dict:
        """Extract text from scanned PDF using OCR"""
        logger.info(f"Processing scanned PDF with OCR: {pdf_path}")
        
        pages_data = []
        
        try:
            # Convert PDF to images
            logger.info("Converting PDF pages to images...")
            images = convert_from_path(pdf_path, dpi=300)
            
            for i, pil_image in enumerate(images):
                logger.info(f"Processing page {i + 1}/{len(images)}")
                
                # Convert PIL to OpenCV
                image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
                
                page_data = {
                    'page_number': i + 1,
                    'method': 'ocr'
                }
                
                # YOLO layout analysis (if enabled)
                if use_yolo:
                    layout_analysis = self.yolo_service.analyze_document(
                        image,
                        extract_regions=True
                    )
                    page_data['layout'] = layout_analysis

                    regions = layout_analysis.get('regions', [])
                    if regions:
                        # OCR each region separately for better accuracy
                        regions_text = []
                        for region in regions:
                            region_ocr = self.ocr_service.extract_text_hybrid(
                                region['image'],
                                enhance=enhance_images,
                                use_both=False  # Use only Tesseract for speed
                            )
                            regions_text.append({
                                'class': region['class_name'],
                                'text': region_ocr['text'],
                                'confidence': region_ocr['confidence']
                            })
                        page_data['regions_text'] = regions_text
                        page_data['text'] = '\n\n'.join([r['text'] for r in regions_text])
                    else:
                        # YOLO found no regions — fallback to whole-page OCR
                        logger.warning(f"Page {i+1}: YOLO detected 0 regions, falling back to whole-page OCR")
                        ocr_result = self.ocr_service.extract_text_hybrid(
                            image,
                            enhance=enhance_images,
                            use_both=True
                        )
                        page_data['regions_text'] = []
                        page_data['text'] = ocr_result['text']
                        page_data['confidence'] = ocr_result['confidence']
                        page_data['yolo_fallback'] = True
                else:
                    # OCR entire page
                    ocr_result = self.ocr_service.extract_text_hybrid(
                        image,
                        enhance=enhance_images,
                        use_both=True
                    )
                    page_data['text'] = ocr_result['text']
                    page_data['confidence'] = ocr_result['confidence']
                    page_data['ocr_details'] = ocr_result
                
                pages_data.append(page_data)
            
            logger.info(f"Processed {len(pages_data)} pages from scanned PDF")
            
            return {
                'success': True,
                'pdf_type': 'scanned',
                'total_pages': len(pages_data),
                'pages': pages_data
            }
            
        except Exception as e:
            logger.error(f"Scanned PDF processing failed: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def process_pdf(
        self,
        pdf_path: str,
        force_ocr: bool = False,
        use_yolo: bool = True,
        enhance_images: bool = True
    ) -> Dict:
        """
        Process PDF file (auto-detect type or force OCR)
        
        Args:
            pdf_path: Path to PDF file
            force_ocr: Force OCR even for text-based PDFs
            use_yolo: Use YOLO for layout analysis
            enhance_images: Enhance images for low-light
            
        Returns:
            Extraction results
        """
        logger.info(f"Processing PDF: {pdf_path}")
        
        if not Path(pdf_path).exists():
            return {
                'success': False,
                'error': 'File not found'
            }
        
        # Determine processing method
        if force_ocr or not self.is_text_based_pdf(pdf_path):
            return self.extract_scanned(pdf_path, use_yolo, enhance_images)
        else:
            return self.extract_text_based(pdf_path)
