"""
YOLO Service for Document Layout Analysis
Detects tables, text regions, images, and other document elements
"""
import cv2
import numpy as np
from ultralytics import YOLO
from typing import List, Dict, Tuple, Optional
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class YOLOService:
    """YOLO-based document layout analysis"""
    
    # Document element classes — must match dataset/dataset.yaml
    CLASSES = {
        0: 'text',
        1: 'table',
        2: 'header',
        3: 'footer',
        4: 'image',
        5: 'signature',
        6: 'stamp',
        7: 'form_field',
        8: 'title',
        9: 'list'
    }
    
    # Default path for trained document-layout model
    TRAINED_MODEL_PATH = 'runs/detect/document_layout/weights/best.pt'

    def __init__(self, model_path: Optional[str] = None):
        """
        Initialize YOLO service.
        Automatically uses trained document-layout model if available,
        otherwise falls back to yolo11n.pt (COCO general-purpose).

        Args:
            model_path: Explicit path to a YOLO model; auto-detect if None
        """
        if model_path is not None:
            self.model_path = model_path
        elif Path(self.TRAINED_MODEL_PATH).exists():
            self.model_path = self.TRAINED_MODEL_PATH
            logger.info(f"Found trained document model: {self.TRAINED_MODEL_PATH}")
        else:
            self.model_path = None  # will fall back to yolo11n.pt
        self._model = None
        logger.info("YOLO Service initialized")
    
    @property
    def model(self):
        """Lazy load YOLO model"""
        if self._model is None:
            if self.model_path and Path(self.model_path).exists():
                logger.info(f"Loading custom YOLO model from: {self.model_path}")
                self._model = YOLO(self.model_path)
            else:
                # Use pre-trained YOLOv11 for general object detection
                # For production, you'd want a model trained on document layouts
                logger.info("Loading YOLOv11n model (general purpose)")
                self._model = YOLO('yolo11n.pt')
        return self._model
    
    def detect_layout(
        self,
        image: np.ndarray,
        confidence_threshold: float = 0.25,
        iou_threshold: float = 0.45
    ) -> List[Dict]:
        """
        Detect document layout elements
        
        Args:
            image: Input image (numpy array)
            confidence_threshold: Minimum confidence for detection
            iou_threshold: IoU threshold for NMS
            
        Returns:
            List of detected regions with class, bbox, and confidence
        """
        logger.info("Starting YOLO layout detection")
        
        try:
            # Run inference
            results = self.model.predict(
                image,
                conf=confidence_threshold,
                iou=iou_threshold,
                verbose=False
            )
            
            detections = []
            
            # Parse results
            for result in results:
                boxes = result.boxes
                
                for i, box in enumerate(boxes):
                    # Get box coordinates
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    
                    # Get confidence and class
                    conf = float(box.conf[0].cpu().numpy())
                    cls = int(box.cls[0].cpu().numpy())
                    
                    detection = {
                        'class_id': cls,
                        'class_name': self.CLASSES.get(cls, f'class_{cls}'),
                        'confidence': conf,
                        'bbox': {
                            'x': int(x1),
                            'y': int(y1),
                            'width': int(x2 - x1),
                            'height': int(y2 - y1)
                        }
                    }
                    
                    detections.append(detection)
            
            # Sort detections by position (top to bottom, left to right)
            detections = self._sort_regions(detections)
            
            logger.info(f"Detected {len(detections)} layout regions")
            return detections
            
        except Exception as e:
            logger.error(f"YOLO detection failed: {str(e)}")
            return []
    
    def _sort_regions(self, detections: List[Dict]) -> List[Dict]:
        """Sort detected regions in reading order (top to bottom, left to right)"""
        def sort_key(det):
            bbox = det['bbox']
            # Primary sort by y (top to bottom), secondary by x (left to right)
            return (bbox['y'] // 50, bbox['x'])  # Group by ~50px rows
        
        return sorted(detections, key=sort_key)
    
    def extract_regions(
        self,
        image: np.ndarray,
        detections: List[Dict],
        padding: int = 10
    ) -> List[Dict]:
        """
        Extract image regions based on detections
        
        Args:
            image: Original image
            detections: List of detections from detect_layout
            padding: Padding around each region
            
        Returns:
            List of regions with cropped images
        """
        regions = []
        h, w = image.shape[:2]
        
        for i, det in enumerate(detections):
            bbox = det['bbox']
            
            # Add padding
            x1 = max(0, bbox['x'] - padding)
            y1 = max(0, bbox['y'] - padding)
            x2 = min(w, bbox['x'] + bbox['width'] + padding)
            y2 = min(h, bbox['y'] + bbox['height'] + padding)
            
            # Crop region
            region_img = image[y1:y2, x1:x2]
            
            region = {
                'index': i,
                'class_name': det['class_name'],
                'confidence': det['confidence'],
                'bbox': det['bbox'],
                'image': region_img
            }
            
            regions.append(region)
        
        logger.info(f"Extracted {len(regions)} regions")
        return regions
    
    def visualize_detections(
        self,
        image: np.ndarray,
        detections: List[Dict],
        output_path: Optional[str] = None
    ) -> np.ndarray:
        """
        Visualize YOLO detections on image
        
        Args:
            image: Original image
            detections: List of detections
            output_path: Optional path to save visualization
            
        Returns:
            Image with bounding boxes and labels
        """
        # Create a copy
        vis_image = image.copy()
        
        # Convert to BGR if grayscale
        if len(vis_image.shape) == 2:
            vis_image = cv2.cvtColor(vis_image, cv2.COLOR_GRAY2BGR)
        
        # Color map for different classes
        colors = {
            'text': (0, 255, 0),      # Green
            'table': (255, 0, 0),     # Blue
            'figure': (0, 165, 255),  # Orange
            'header': (255, 255, 0),  # Cyan
            'footer': (255, 0, 255),  # Magenta
            'list': (0, 255, 255)     # Yellow
        }
        
        # Draw each detection
        for det in detections:
            bbox = det['bbox']
            class_name = det['class_name']
            conf = det['confidence']
            
            color = colors.get(class_name, (128, 128, 128))
            
            # Draw rectangle
            cv2.rectangle(
                vis_image,
                (bbox['x'], bbox['y']),
                (bbox['x'] + bbox['width'], bbox['y'] + bbox['height']),
                color,
                2
            )
            
            # Add label
            label = f"{class_name}: {conf:.2f}"
            label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            
            # Draw label background
            cv2.rectangle(
                vis_image,
                (bbox['x'], bbox['y'] - label_size[1] - 10),
                (bbox['x'] + label_size[0], bbox['y']),
                color,
                -1
            )
            
            # Draw label text
            cv2.putText(
                vis_image,
                label,
                (bbox['x'], bbox['y'] - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )
        
        # Save if path provided
        if output_path:
            cv2.imwrite(output_path, vis_image)
            logger.info(f"Visualization saved to: {output_path}")
        
        return vis_image
    
    def analyze_document(
        self,
        image: np.ndarray,
        extract_regions: bool = True
    ) -> Dict:
        """
        Complete document layout analysis
        
        Args:
            image: Input document image
            extract_regions: Whether to extract region images
            
        Returns:
            Complete analysis with detections and regions
        """
        logger.info("Starting complete document analysis")
        
        # Detect layout
        detections = self.detect_layout(image)
        
        # Extract regions if requested
        regions = []
        if extract_regions and detections:
            regions = self.extract_regions(image, detections)
        
        # Count elements by type
        element_counts = {}
        for det in detections:
            class_name = det['class_name']
            element_counts[class_name] = element_counts.get(class_name, 0) + 1
        
        result = {
            'total_regions': len(detections),
            'element_counts': element_counts,
            'detections': detections,
            'regions': regions
        }
        
        logger.info(f"Document analysis complete: {element_counts}")
        return result
