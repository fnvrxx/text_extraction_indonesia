"""
OCR Service with support for multiple engines and languages
Optimized for low-light document photos
"""
import pytesseract
import easyocr
import cv2
import numpy as np
from PIL import Image
from typing import Any, Dict, List, Optional, Tuple
import logging
from pathlib import Path

from .image_enhancer import ImageEnhancer

logger = logging.getLogger(__name__)


class OCRService:
    """OCR service with Tesseract and EasyOCR support"""
    
    def __init__(self, languages: List[str] = ['id', 'en']):
        """
        Initialize OCR service
        
        Args:
            languages: List of language codes (e.g., ['id', 'en'] for Indonesian and English)
        """
        self.languages = languages
        self.enhancer = ImageEnhancer()
        
        # Initialize EasyOCR reader (lazy loading)
        self._easyocr_reader = None
        
        logger.info(f"OCR Service initialized with languages: {languages}")
    
    @property
    def easyocr_reader(self):
        """Lazy load EasyOCR reader"""
        if self._easyocr_reader is None:
            logger.info("Loading EasyOCR reader...")
            self._easyocr_reader = easyocr.Reader(self.languages, gpu=False)
        return self._easyocr_reader
    
    def extract_text_tesseract(
        self,
        image: np.ndarray,
        lang: str = 'ind+eng',
        config: str = '--oem 3 --psm 6'
    ) -> Dict[str, Any]:
        """
        Extract text using Tesseract OCR
        
        Args:
            image: Input image (numpy array)
            lang: Language(s) for Tesseract (ind for Indonesian, eng for English)
            config: Tesseract configuration
            
        Returns:
            Dictionary with text, confidence, and details
        """
        try:
            # Get detailed data
            data = pytesseract.image_to_data(
                image,
                lang=lang,
                config=config,
                output_type=pytesseract.Output.DICT
            )
            
            # Extract text
            text = pytesseract.image_to_string(image, lang=lang, config=config)
            
            # Calculate average confidence
            confidences = [
                int(conf) for conf in data['conf'] 
                if conf != '-1' and str(conf).strip()
            ]
            avg_confidence = np.mean(confidences) if confidences else 0
            
            # Extract words with bounding boxes
            words_data = []
            n_boxes = len(data['text'])
            for i in range(n_boxes):
                if int(data['conf'][i]) > 0:
                    words_data.append({
                        'text': data['text'][i],
                        'confidence': int(data['conf'][i]),
                        'bbox': {
                            'x': data['left'][i],
                            'y': data['top'][i],
                            'width': data['width'][i],
                            'height': data['height'][i]
                        }
                    })
            
            logger.info(f"Tesseract extracted {len(words_data)} words with avg confidence: {avg_confidence:.2f}%")
            
            return {
                'engine': 'tesseract',
                'text': text.strip(),
                'confidence': avg_confidence,
                'words': words_data,
                'language': lang
            }
            
        except Exception as e:
            logger.error(f"Tesseract OCR failed: {str(e)}")
            return {
                'engine': 'tesseract',
                'text': '',
                'confidence': 0,
                'words': [],
                'error': str(e)
            }
    
    def extract_text_easyocr(
        self,
        image: np.ndarray,
        detail: int = 1
    ) -> Dict[str, Any]:
        """
        Extract text using EasyOCR
        
        Args:
            image: Input image (numpy array)
            detail: 0 for simple text, 1 for detailed results
            
        Returns:
            Dictionary with text, confidence, and details
        """
        try:
            # EasyOCR expects RGB
            if len(image.shape) == 2:
                image_rgb = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
            elif image.shape[2] == 4:
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGRA2RGB)
            else:
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Perform OCR
            results = self.easyocr_reader.readtext(image_rgb, detail=detail)
            
            # Parse results
            words_data = []
            all_text = []
            confidences = []
            
            for result in results:
                bbox, text, conf = result
                all_text.append(text)
                confidences.append(conf)
                
                # Convert bbox to standard format
                x_coords = [point[0] for point in bbox]
                y_coords = [point[1] for point in bbox]
                
                words_data.append({
                    'text': text,
                    'confidence': conf * 100,  # Convert to percentage
                    'bbox': {
                        'x': int(min(x_coords)),
                        'y': int(min(y_coords)),
                        'width': int(max(x_coords) - min(x_coords)),
                        'height': int(max(y_coords) - min(y_coords))
                    }
                })
            
            avg_confidence = np.mean(confidences) * 100 if confidences else 0
            combined_text = ' '.join(all_text)
            
            logger.info(f"EasyOCR extracted {len(words_data)} words with avg confidence: {avg_confidence:.2f}%")
            
            return {
                'engine': 'easyocr',
                'text': combined_text,
                'confidence': avg_confidence,
                'words': words_data,
                'language': ','.join(self.languages)
            }
            
        except Exception as e:
            logger.error(f"EasyOCR failed: {str(e)}")
            return {
                'engine': 'easyocr',
                'text': '',
                'confidence': 0,
                'words': [],
                'error': str(e)
            }
    
    def extract_text_hybrid(
        self,
        image: np.ndarray,
        enhance: bool = True,
        use_both: bool = True
    ) -> Dict[str, Any]:
        """
        Hybrid OCR using both engines and selecting best result
        
        Args:
            image: Input image
            enhance: Apply image enhancement for low-light
            use_both: Use both engines and compare
            
        Returns:
            Best OCR result
        """
        logger.info("Starting hybrid OCR extraction")
        
        # Enhance image if needed
        if enhance:
            processed_image = self.enhancer.process_for_ocr(image)
        else:
            processed_image = image
        
        results = []
        
        # Try Tesseract
        tesseract_result = self.extract_text_tesseract(processed_image)
        results.append(tesseract_result)
        
        # Try EasyOCR if requested
        if use_both:
            easyocr_result = self.extract_text_easyocr(processed_image)
            results.append(easyocr_result)
        
        # Select best result based on confidence
        best_result = max(results, key=lambda x: x.get('confidence', 0))
        
        logger.info(f"Best result from {best_result['engine']} with confidence: {best_result['confidence']:.2f}%")
        
        # Add all results for comparison
        best_result['all_results'] = results
        
        return best_result
    
    def extract_from_file(
        self,
        file_path: str,
        enhance: bool = True,
        use_both: bool = True
    ) -> Dict[str, Any]:
        """
        Extract text from image file
        
        Args:
            file_path: Path to image file
            enhance: Apply enhancement
            use_both: Use both OCR engines
            
        Returns:
            OCR result
        """
        logger.info(f"Extracting text from file: {file_path}")
        
        # Load image
        image = cv2.imread(file_path)
        
        if image is None:
            logger.error(f"Failed to load image: {file_path}")
            return {
                'engine': 'none',
                'text': '',
                'confidence': 0,
                'error': 'Failed to load image'
            }
        
        return self.extract_text_hybrid(image, enhance=enhance, use_both=use_both)
    
    def visualize_results(
        self,
        image: np.ndarray,
        ocr_result: Dict[str, Any],
        output_path: Optional[str] = None
    ) -> np.ndarray:
        """
        Visualize OCR results with bounding boxes
        
        Args:
            image: Original image
            ocr_result: OCR result dictionary
            output_path: Optional path to save visualization
            
        Returns:
            Image with bounding boxes drawn
        """
        # Create a copy
        vis_image = image.copy()
        
        # Convert to BGR if grayscale
        if len(vis_image.shape) == 2:
            vis_image = cv2.cvtColor(vis_image, cv2.COLOR_GRAY2BGR)
        
        # Draw bounding boxes
        for word_data in ocr_result.get('words', []):
            bbox = word_data['bbox']
            conf = word_data['confidence']
            
            # Color based on confidence (green = high, red = low)
            if conf > 80:
                color = (0, 255, 0)  # Green
            elif conf > 50:
                color = (0, 255, 255)  # Yellow
            else:
                color = (0, 0, 255)  # Red
            
            # Draw rectangle
            cv2.rectangle(
                vis_image,
                (bbox['x'], bbox['y']),
                (bbox['x'] + bbox['width'], bbox['y'] + bbox['height']),
                color,
                2
            )
            
            # Add confidence text
            cv2.putText(
                vis_image,
                f"{conf:.0f}%",
                (bbox['x'], bbox['y'] - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                color,
                1
            )
        
        # Save if path provided
        if output_path:
            cv2.imwrite(output_path, vis_image)
            logger.info(f"Visualization saved to: {output_path}")
        
        return vis_image
