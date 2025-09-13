"""
Simple QR Code Detector for Image Folder using OpenCV

This script detects QR codes in all images within a specified folder
using OpenCV's built-in QRCodeDetector and prints the decoded data.
"""

import os
import logging
import traceback
from typing import List, Tuple, Optional
import cv2
import numpy as np
from pathlib import Path


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SimpleQRDetector:
    """
    Simple QR code detector using OpenCV's QRCodeDetector.
    """
    
    def __init__(self, folder_path: str, output_folder: str = "./decoded-folder"):
        """
        Initialize the QR detector.
        
        Args:
            folder_path: Path to the folder containing images
            output_folder: Path to save images with decoded text
        """
        self.folder_path = folder_path
        self.output_folder = output_folder
        self.supported_formats = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif'}
        self.qr_detector = cv2.QRCodeDetector()
        
        # Create output folder if it doesn't exist
        Path(self.output_folder).mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Initialized QR detector for folder: {folder_path}")
        logger.info(f"Output folder: {output_folder}")
    
    def get_image_files(self) -> List[str]:
        """
        Get all image files from the folder.
        
        Returns:
            List of image file paths
        """
        try:
            image_files = []
            for filename in os.listdir(self.folder_path):
                if any(filename.lower().endswith(ext) for ext in self.supported_formats):
                    image_files.append(os.path.join(self.folder_path, filename))
            
            # Sort files for consistent processing order
            image_files.sort()
            logger.info(f"Found {len(image_files)} image files")
            return image_files
            
        except Exception as e:
            logger.error(f"Error getting image files: {e}")
            logger.error(traceback.format_exc())
            return []
    
    def detect_qr_codes(self, image_path: str) -> List[dict]:
        """
        Detect QR codes in a single image using OpenCV.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            List of dictionaries containing QR code data and metadata
        """
        try:
            # Load image
            image = cv2.imread(image_path)
            if image is None:
                logger.warning(f"Could not load image: {image_path}")
                return []
            
            # Detect and decode QR codes
            data, bbox, _ = self.qr_detector.detectAndDecode(image)
            
            results = []
            if data:  # If QR code data was found
                # Convert bbox to a more usable format
                if bbox is not None and len(bbox) > 0:
                    # bbox is a 3D array, get the first (and usually only) QR code
                    points = bbox[0]  # Shape: (4, 2) - 4 corner points
                    
                    # Calculate bounding box coordinates
                    x_coords = points[:, 0]
                    y_coords = points[:, 1]
                    x_min, x_max = int(np.min(x_coords)), int(np.max(x_coords))
                    y_min, y_max = int(np.min(y_coords)), int(np.max(y_coords))
                    
                    bbox_info = {
                        'x': x_min,
                        'y': y_min,
                        'width': x_max - x_min,
                        'height': y_max - y_min,
                        'corners': points.tolist()
                    }
                else:
                    bbox_info = {
                        'x': 0, 'y': 0, 'width': 0, 'height': 0,
                        'corners': []
                    }
                
                results.append({
                    'data': data,
                    'type': 'QRCODE',
                    'bbox': bbox_info,
                    'image_path': image_path
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Error detecting QR codes in {image_path}: {e}")
            logger.error(traceback.format_exc())
            return []
    
    def draw_text_on_image(self, image: np.ndarray, qr_codes: List[dict]) -> np.ndarray:
        """
        Draw decoded text on the image.
        
        Args:
            image: Input image
            qr_codes: List of detected QR codes with data
            
        Returns:
            Image with text drawn on it
        """
        try:
            # Create a copy of the image to avoid modifying the original
            result_image = image.copy()
            
            for i, qr in enumerate(qr_codes):
                # Get text to display
                text = qr['data']
                bbox = qr['bbox']
                
                # Position for text (below the QR code)
                text_x = bbox['x']
                text_y = bbox['y'] + bbox['height'] + 30
                
                # Ensure text position is within image bounds
                text_x = max(10, min(text_x, image.shape[1] - 200))
                text_y = max(30, min(text_y, image.shape[0] - 10))
                
                # Draw background rectangle for better text visibility
                cv2.rectangle(
                    result_image,
                    (text_x - 5, text_y - 25),
                    (text_x + len(text) * 12, text_y + 5),
                    (255, 255, 255),
                    -1
                )
                
                # Draw text
                cv2.putText(
                    result_image,
                    text,
                    (text_x, text_y),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 0, 0),  # Black text
                    2,
                    cv2.LINE_AA
                )
                
                # Draw bounding box around QR code
                cv2.rectangle(
                    result_image,
                    (bbox['x'], bbox['y']),
                    (bbox['x'] + bbox['width'], bbox['y'] + bbox['height']),
                    (0, 255, 0),  # Green rectangle
                    2
                )
            
            return result_image
            
        except Exception as e:
            logger.error(f"Error drawing text on image: {e}")
            logger.error(traceback.format_exc())
            return image
    
    def save_decoded_image(self, image_path: str, qr_codes: List[dict]) -> bool:
        """
        Save image with decoded text drawn on it.
        
        Args:
            image_path: Path to the original image
            qr_codes: List of detected QR codes
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Load the original image
            image = cv2.imread(image_path)
            if image is None:
                logger.warning(f"Could not load image: {image_path}")
                return False
            
            # Draw text on image if QR codes were found
            if qr_codes:
                image_with_text = self.draw_text_on_image(image, qr_codes)
            else:
                # If no QR codes found, just copy the original image
                image_with_text = image.copy()
            
            # Create output filename
            filename = os.path.basename(image_path)
            name, ext = os.path.splitext(filename)
            output_filename = f"{name}_decoded{ext}"
            output_path = os.path.join(self.output_folder, output_filename)
            
            # Save the image
            success = cv2.imwrite(output_path, image_with_text)
            if success:
                logger.info(f"Saved decoded image: {output_filename}")
                return True
            else:
                logger.error(f"Failed to save image: {output_path}")
                return False
                
        except Exception as e:
            logger.error(f"Error saving decoded image {image_path}: {e}")
            logger.error(traceback.format_exc())
            return False
    
    def process_folder(self) -> List[dict]:
        """
        Process all images in the folder and detect QR codes.
        
        Returns:
            List of all detected QR codes with metadata
        """
        try:
            logger.info("Starting QR code detection process")
            
            # Get all image files
            image_files = self.get_image_files()
            if not image_files:
                logger.warning("No image files found in folder")
                return []
            
            all_qr_codes = []
            processed_count = 0
            found_qr_count = 0
            saved_count = 0
            
            # Process each image
            for image_path in image_files:
                try:
                    qr_codes = self.detect_qr_codes(image_path)
                    all_qr_codes.extend(qr_codes)
                    
                    if qr_codes:
                        found_qr_count += len(qr_codes)
                        logger.info(f"Found {len(qr_codes)} QR code(s) in {os.path.basename(image_path)}")
                        for qr in qr_codes:
                            logger.info(f"  - Data: {qr['data']}")
                    
                    # Save image with decoded text
                    if self.save_decoded_image(image_path, qr_codes):
                        saved_count += 1
                    
                    processed_count += 1
                    
                    # Log progress every 20 images
                    if processed_count % 20 == 0:
                        logger.info(f"Processed {processed_count}/{len(image_files)} images")
                        
                except Exception as e:
                    logger.error(f"Error processing {image_path}: {e}")
                    continue
            
            logger.info(f"Processing complete: {processed_count} images processed, {found_qr_count} QR codes found, {saved_count} images saved")
            return all_qr_codes
            
        except Exception as e:
            logger.error(f"Error processing folder: {e}")
            logger.error(traceback.format_exc())
            return []
    
    def print_results(self, qr_codes: List[dict]) -> None:
        """
        Print the detection results in a formatted way.
        
        Args:
            qr_codes: List of detected QR codes
        """
        try:
            if not qr_codes:
                print("❌ No QR codes found in any images")
                return
            
            print(f"\n✅ Found {len(qr_codes)} QR code(s) total:")
            print(f"📁 Decoded images saved to: {self.output_folder}")
            print("=" * 80)
            
            for i, qr in enumerate(qr_codes, 1):
                print(f"\n{i}. Image: {os.path.basename(qr['image_path'])}")
                print(f"   Data: {qr['data']}")
                print(f"   Type: {qr['type']}")
                print(f"   Position: x={qr['bbox']['x']}, y={qr['bbox']['y']}, "
                      f"w={qr['bbox']['width']}, h={qr['bbox']['height']}")
                if qr['bbox']['corners']:
                    print(f"   Corners: {qr['bbox']['corners']}")
            
            print("=" * 80)
            
        except Exception as e:
            logger.error(f"Error printing results: {e}")
            logger.error(traceback.format_exc())


def main():
    """
    Main function to run the QR code detection.
    """
    try:
        # Folder path
        folder_path = "/Users/hankvo/Projects/project/stream-sync/camera-2"
        
        print("🔍 Simple QR Code Detector (OpenCV)")
        print(f"📁 Processing folder: {folder_path}")
        print("-" * 50)
        
        # Create detector and process folder
        detector = SimpleQRDetector(folder_path)
        qr_codes = detector.process_folder()
        
        # Print results
        detector.print_results(qr_codes)
        
    except Exception as e:
        logger.error(f"Error in main: {e}")
        logger.error(traceback.format_exc())
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    main()