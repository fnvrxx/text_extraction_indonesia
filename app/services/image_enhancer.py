"""
Image Enhancement Service
Specialized for low-light document photos with advanced pre-processing
"""
import cv2
import numpy as np
from PIL import Image
from typing import Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class ImageEnhancer:
    """Enhanced image processing for low-light document photos"""
    
    def __init__(self):
        self.clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    
    def enhance_low_light(self, image: np.ndarray) -> np.ndarray:
        """
        Comprehensive enhancement for low-light photos
        
        Args:
            image: Input image as numpy array (BGR or RGB)
            
        Returns:
            Enhanced image ready for OCR
        """
        logger.info("Starting low-light enhancement pipeline")
        
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()
        
        # Step 1: Gamma correction for brightness
        gamma_corrected = self._gamma_correction(gray, gamma=1.5)
        
        # Step 2: CLAHE (Contrast Limited Adaptive Histogram Equalization)
        clahe_enhanced = self.clahe.apply(gamma_corrected)
        
        # Step 3: Bilateral filter to reduce noise while preserving edges
        denoised = cv2.bilateralFilter(clahe_enhanced, 9, 75, 75)
        
        # Step 4: Adaptive thresholding for better text separation
        binary = cv2.adaptiveThreshold(
            denoised,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            11,
            2
        )
        
        # Step 5: Morphological operations to clean up
        kernel = np.ones((2, 2), np.uint8)
        cleaned = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
        
        logger.info("Low-light enhancement completed")
        return cleaned
    
    def _gamma_correction(self, image: np.ndarray, gamma: float = 1.0) -> np.ndarray:
        """Apply gamma correction to brighten dark images"""
        inv_gamma = 1.0 / gamma
        table = np.array([
            ((i / 255.0) ** inv_gamma) * 255 
            for i in range(256)
        ]).astype("uint8")
        return cv2.LUT(image, table)
    
    def auto_enhance(self, image: np.ndarray) -> np.ndarray:
        """
        Automatically detect and enhance image based on brightness
        
        Args:
            image: Input image
            
        Returns:
            Enhanced image
        """
        # Convert to grayscale for analysis
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()
        
        # Calculate average brightness
        avg_brightness = np.mean(gray)
        logger.info(f"Average brightness: {avg_brightness:.2f}")
        
        # If image is dark (low light), apply enhancement
        if avg_brightness < 100:
            logger.info("Low light detected, applying enhancement")
            return self.enhance_low_light(image)
        else:
            logger.info("Normal lighting, applying standard processing")
            return self._standard_processing(gray)
    
    def _standard_processing(self, gray: np.ndarray) -> np.ndarray:
        """Standard processing for normal-light images"""
        # Denoise
        denoised = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)
        
        # Sharpen
        kernel = np.array([[-1,-1,-1],
                          [-1, 9,-1],
                          [-1,-1,-1]])
        sharpened = cv2.filter2D(denoised, -1, kernel)
        
        # Adaptive threshold
        binary = cv2.adaptiveThreshold(
            sharpened,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            11,
            2
        )
        
        return binary
    
    def deskew(self, image: np.ndarray) -> np.ndarray:
        """Detect and correct skew in document images"""
        coords = np.column_stack(np.where(image > 0))
        if coords.size == 0:
            return image
        angle = cv2.minAreaRect(coords)[-1]
        
        if angle < -45:
            angle = -(90 + angle)
        else:
            angle = -angle
        
        # Only deskew if angle is significant
        if abs(angle) > 0.5:
            (h, w) = image.shape[:2]
            center = (w // 2, h // 2)
            M = cv2.getRotationMatrix2D(center, angle, 1.0)
            rotated = cv2.warpAffine(
                image,
                M,
                (w, h),
                flags=cv2.INTER_CUBIC,
                borderMode=cv2.BORDER_REPLICATE
            )
            logger.info(f"Deskewed image by {angle:.2f} degrees")
            return rotated
        
        return image
    
    def remove_shadows(self, image: np.ndarray) -> np.ndarray:
        """Remove shadows from document images (useful for photos)"""
        if len(image.shape) == 3:
            rgb_planes = cv2.split(image)
            result_planes = []
            
            for plane in rgb_planes:
                dilated = cv2.dilate(plane, np.ones((7, 7), np.uint8))
                bg = cv2.medianBlur(dilated, 21)
                diff = 255 - cv2.absdiff(plane, bg)
                result_planes.append(diff)
            
            return cv2.merge(result_planes)
        else:
            dilated = cv2.dilate(image, np.ones((7, 7), np.uint8))
            bg = cv2.medianBlur(dilated, 21)
            return 255 - cv2.absdiff(image, bg)
    
    def process_for_ocr(
        self,
        image: np.ndarray,
        auto_detect: bool = True,
        remove_shadow: bool = True,
        deskew_image: bool = True
    ) -> np.ndarray:
        """
        Complete processing pipeline for OCR
        
        Args:
            image: Input image
            auto_detect: Automatically detect low light
            remove_shadow: Apply shadow removal
            deskew_image: Correct skew
            
        Returns:
            Processed image ready for OCR
        """
        logger.info("Starting complete OCR pre-processing pipeline")
        
        # Remove shadows first (if enabled)
        if remove_shadow:
            image = self.remove_shadows(image)
        
        # Auto-enhance based on brightness
        if auto_detect:
            enhanced = self.auto_enhance(image)
        else:
            enhanced = self.enhance_low_light(image)
        
        # Deskew if needed
        if deskew_image:
            enhanced = self.deskew(enhanced)
        
        logger.info("OCR pre-processing completed")
        return enhanced
    
    @staticmethod
    def pil_to_cv2(pil_image: Image.Image) -> np.ndarray:
        """Convert PIL Image to OpenCV format"""
        return cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
    
    @staticmethod
    def cv2_to_pil(cv2_image: np.ndarray) -> Image.Image:
        """Convert OpenCV image to PIL format"""
        if len(cv2_image.shape) == 2:
            return Image.fromarray(cv2_image)
        else:
            return Image.fromarray(cv2.cvtColor(cv2_image, cv2.COLOR_BGR2RGB))
