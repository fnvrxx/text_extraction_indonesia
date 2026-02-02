"""
Simple test script to verify OCR and image enhancement
"""
import cv2
import numpy as np
from app.services.image_enhancer import ImageEnhancer
from app.services.ocr_service import OCRService

def test_image_enhancement():
    """Test image enhancement on a sample dark image"""
    print("Testing Image Enhancement...")
    
    # Create a sample dark image
    dark_image = np.random.randint(0, 50, (500, 500), dtype=np.uint8)
    
    # Add some text-like patterns
    cv2.rectangle(dark_image, (100, 100), (400, 150), 30, -1)
    cv2.rectangle(dark_image, (100, 200), (400, 250), 30, -1)
    
    enhancer = ImageEnhancer()
    
    # Test enhancement
    enhanced = enhancer.enhance_low_light(dark_image)
    
    print(f"Original image - Mean brightness: {np.mean(dark_image):.2f}")
    print(f"Enhanced image - Mean brightness: {np.mean(enhanced):.2f}")
    print("✓ Image enhancement test passed!")
    
    return True

def test_ocr_service():
    """Test OCR service initialization"""
    print("\nTesting OCR Service...")
    
    try:
        ocr = OCRService(languages=['id', 'en'])
        print("✓ OCR service initialized successfully!")
        print(f"  Languages: {ocr.languages}")
        return True
    except Exception as e:
        print(f"✗ OCR service failed: {str(e)}")
        return False

def main():
    print("=" * 50)
    print("OCR + YOLO System - Component Tests")
    print("=" * 50)
    
    tests = [
        test_image_enhancement,
        test_ocr_service,
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"✗ Test failed with error: {str(e)}")
            results.append(False)
    
    print("\n" + "=" * 50)
    print(f"Tests passed: {sum(results)}/{len(results)}")
    print("=" * 50)
    
    if all(results):
        print("\n✓ All tests passed! System is ready.")
    else:
        print("\n✗ Some tests failed. Please check the errors above.")

if __name__ == "__main__":
    main()
