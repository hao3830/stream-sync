"""
Simple QR Code Detection Module

This module provides functionality to detect and decode QR codes from images
using OpenCV QRCodeDetector.
"""

import cv2
import logging
from typing import List, Optional, Tuple
import traceback

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class QRCodeDetector:
    """
    A simple QR code detector class that can detect and decode QR codes from images.
    Uses OpenCV's built-in QRCodeDetector for detection and decoding.
    """
    
    def __init__(self) -> None:
        """Initialize the QR code detector."""
        self.detector = cv2.QRCodeDetector()
        logger.info("QRCodeDetector initialized")
    
    def detect_qr_codes(self, image_path: str) -> List[dict]:
        """
        Detect QR codes from an image file.
        
        Args:
            image_path (str): Path to the image file
            
        Returns:
            List[dict]: List of detected QR codes with their data and positions
                       Each dict contains: {'data': str, 'rect': tuple, 'points': list}
        """
        try:
            # Read the image
            image = cv2.imread(image_path)
            if image is None:
                logger.error(f"Could not read image from {image_path}")
                return []
            
            # Detect and decode QR codes
            data, bbox, _ = self.detector.detectAndDecode(image)
            
            results = []
            if data:
                # Handle single QR code
                if isinstance(data, str):
                    data = [data]
                    bbox = [bbox]
                
                for i, qr_data in enumerate(data):
                    if qr_data:  # Only process non-empty data
                        # Get bounding box coordinates
                        points = bbox[i].astype(int)
                        
                        # Calculate rectangle from points
                        x_coords = points[:, 0]
                        y_coords = points[:, 1]
                        x, y = int(x_coords.min()), int(y_coords.min())
                        w, h = int(x_coords.max() - x), int(y_coords.max() - y)
                        
                        result = {
                            'data': qr_data,
                            'rect': (x, y, w, h),
                            'points': points.tolist()
                        }
                        results.append(result)
                        
                        logger.info(f"Detected QR code: {qr_data}")
            
            logger.info(f"Total QR codes detected: {len(results)}")
            return results
            
        except Exception as e:
            logger.error(f"Error detecting QR codes: {str(e)}")
            logger.error(f"Traceback: {traceback.format_exc()}")
            return []
    
    def detect_qr_codes_from_array(self, image_array) -> List[dict]:
        """
        Detect QR codes from a numpy array (OpenCV image).
        
        Args:
            image_array: OpenCV image as numpy array
            
        Returns:
            List[dict]: List of detected QR codes with their data and positions
        """
        try:
            # Detect and decode QR codes
            data, bbox, _ = self.detector.detectAndDecode(image_array)
            
            results = []
            if data:
                # Handle single QR code
                if isinstance(data, str):
                    data = [data]
                    bbox = [bbox]
                
                for i, qr_data in enumerate(data):
                    if qr_data:  # Only process non-empty data
                        # Get bounding box coordinates
                        points = bbox[i].astype(int)
                        
                        # Calculate rectangle from points
                        x_coords = points[:, 0]
                        y_coords = points[:, 1]
                        x, y = int(x_coords.min()), int(y_coords.min())
                        w, h = int(x_coords.max() - x), int(y_coords.max() - y)
                        
                        result = {
                            'data': qr_data,
                            'rect': (x, y, w, h),
                            'points': points.tolist()
                        }
                        results.append(result)
                        
                        logger.info(f"Detected QR code: {qr_data}")
            
            return results
            
        except Exception as e:
            logger.error(f"Error detecting QR codes from array: {str(e)}")
            logger.error(f"Traceback: {traceback.format_exc()}")
            return []
    
    def draw_qr_codes(self, image_path: str, output_path: str) -> bool:
        """
        Detect QR codes and draw bounding boxes around them, then save the result.
        
        Args:
            image_path (str): Path to input image
            output_path (str): Path to save output image with drawn boxes
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Read the image
            image = cv2.imread(image_path)
            if image is None:
                logger.error(f"Could not read image from {image_path}")
                return False
            
            # Detect QR codes
            qr_codes = self.detect_qr_codes_from_array(image)
            
            # Draw bounding boxes
            for qr_code in qr_codes:
                rect = qr_code['rect']
                x, y, w, h = rect
                
                # Draw rectangle
                cv2.rectangle(image, (x, y), (x + w, y + h), (0, 255, 0), 2)
                
                # Draw text
                cv2.putText(image, qr_code['data'], (x, y - 10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            # Save the result
            cv2.imwrite(output_path, image)
            logger.info(f"Output image saved to {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error drawing QR codes: {str(e)}")
            logger.error(f"Traceback: {traceback.format_exc()}")
            return False


def test_qr_detection() -> None:
    """
    Test function to demonstrate QR code detection functionality.
    """
    logger.info("Starting QR code detection test")
    
    # Initialize detector
    detector = QRCodeDetector()
    
    # Test with a sample image (you can replace this with your own image path)
    test_image_path = "/Users/hankvo/Projects/project/stream-sync/data2.png"
    
    # Check if test image exists
    import os
    if not os.path.exists(test_image_path):
        logger.warning(f"Test image {test_image_path} not found. Please provide a valid image path.")
        return
    
    # Detect QR codes
    qr_codes = detector.detect_qr_codes(test_image_path)
    
    if qr_codes:
        logger.info(f"Found {len(qr_codes)} QR code(s):")
        for i, qr_code in enumerate(qr_codes):
            logger.info(f"  QR Code {i+1}: {qr_code['data']}")
            logger.info(f"  Position: {qr_code['rect']}")
    else:
        logger.info("No QR codes detected")
    
    # Draw and save result
    output_path = "qr_detection_result.jpg"
    success = detector.draw_qr_codes(test_image_path, output_path)
    if success:
        logger.info(f"Result image saved to {output_path}")


if __name__ == "__main__":
    test_qr_detection()
