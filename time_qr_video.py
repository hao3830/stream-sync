"""
Time-based QR Code Video Generator

This module generates a video with QR codes that display the current UTC time,
updating every frame at 30 FPS for 3 minutes duration.
"""

import logging
import traceback
from datetime import datetime, timezone
from typing import Optional, Tuple
import qrcode
from qrcode.constants import ERROR_CORRECT_H
from PIL import Image, ImageDraw, ImageFont
import cv2
import numpy as np


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TimeQRVideoGenerator:
    """
    Generates a video with QR codes displaying current UTC time.
    """
    
    def __init__(
        self,
        fps: int = 30,
        duration_seconds: int = 180,  # 3 minutes
        qr_size: int = 50,
        border: int = 20,
        video_width: int = 800,
        video_height: int = 600
    ):
        """
        Initialize the TimeQRVideoGenerator.
        
        Args:
            fps: Frames per second for the video
            duration_seconds: Duration of the video in seconds
            qr_size: Size of QR code modules in pixels
            border: Border size around QR code
            video_width: Width of the output video
            video_height: Height of the output video
        """
        self.fps = fps
        self.duration_seconds = duration_seconds
        self.total_frames = fps * duration_seconds
        self.qr_size = qr_size
        self.border = border
        self.video_width = video_width
        self.video_height = video_height
        
        logger.info(f"Initialized TimeQRVideoGenerator: {fps} FPS, {duration_seconds}s duration, {self.total_frames} total frames")
    
    def get_current_utc_time(self) -> str:
        """
        Get the current UTC time as a formatted string.
        
        Returns:
            Formatted UTC time string
        """
        try:
            utc_now = datetime.now(timezone.utc)
            return utc_now.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3] + " UTC"  # Include milliseconds
        except Exception as e:
            logger.error(f"Error getting UTC time: {e}")
            logger.error(traceback.format_exc())
            return "ERROR: Unable to get time"
    
    def create_qr_code(self, data: str) -> Image.Image:
        """
        Create a QR code image from the given data.
        
        Args:
            data: String data to encode in QR code
            
        Returns:
            PIL Image object containing the QR code
        """
        try:
            qr = qrcode.QRCode(
                version=None,  # Let the library choose the smallest version that fits
                error_correction=ERROR_CORRECT_H,  # Most robust error correction
                box_size=self.qr_size,
                border=self.border
            )
            
            qr.add_data(data)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            return img
            
        except Exception as e:
            logger.error(f"Error creating QR code: {e}")
            logger.error(traceback.format_exc())
            # Return a simple error image
            error_img = Image.new('RGB', (200, 200), 'white')
            draw = ImageDraw.Draw(error_img)
            draw.text((10, 10), "QR Error", fill='red')
            return error_img
    
    def create_frame_with_text(self, qr_img: Image.Image, time_text: str) -> np.ndarray:
        """
        Create a video frame with QR code and time text.
        
        Args:
            qr_img: PIL Image of the QR code
            time_text: Text to display below the QR code
            
        Returns:
            OpenCV image array (BGR format)
        """
        try:
            # Create a white background
            frame = Image.new('RGB', (self.video_width, self.video_height), 'white')
            
            # Ensure QR code is in RGB mode
            if qr_img.mode != 'RGB':
                qr_img = qr_img.convert('RGB')
            
            # Calculate position to center the QR code
            qr_width, qr_height = qr_img.size
            qr_x = (self.video_width - qr_width) // 2
            qr_y = (self.video_height - qr_height - 60) // 2  # Leave space for text
            
            # Paste QR code onto frame (using 4-item box: x, y, x+width, y+height)
            frame.paste(qr_img, (qr_x, qr_y, qr_x + qr_width, qr_y + qr_height))
            
            # Add time text below QR code
            draw = ImageDraw.Draw(frame)
            
            # Try to use a larger font, fallback to default if not available
            try:
                font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 24)
            except (OSError, IOError):
                try:
                    font = ImageFont.truetype("arial.ttf", 24)
                except (OSError, IOError):
                    font = ImageFont.load_default()
            
            # Calculate text position (centered)
            text_bbox = draw.textbbox((0, 0), time_text, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            text_x = (self.video_width - text_width) // 2
            text_y = qr_y + qr_height + 20
            
            # Draw text
            draw.text((text_x, text_y), time_text, fill='black', font=font)
            
            # Convert PIL image to OpenCV format (BGR)
            frame_cv = cv2.cvtColor(np.array(frame), cv2.COLOR_RGB2BGR)
            return frame_cv
            
        except Exception as e:
            logger.error(f"Error creating frame: {e}")
            logger.error(traceback.format_exc())
            # Return a simple error frame
            error_frame = np.ones((self.video_height, self.video_width, 3), dtype=np.uint8) * 255
            cv2.putText(error_frame, "Frame Error", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            return error_frame
    
    def generate_video(self, output_path: str = "time_qr_video.mp4") -> bool:
        """
        Generate the time-based QR code video.
        
        Args:
            output_path: Path where the video file will be saved
            
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Starting video generation: {self.total_frames} frames at {self.fps} FPS")
            
            # Define the codec and create VideoWriter object
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(
                output_path, 
                fourcc, 
                self.fps, 
                (self.video_width, self.video_height)
            )
            
            if not out.isOpened():
                logger.error("Error: Could not open video writer")
                return False
            
            # Generate frames
            for frame_num in range(self.total_frames):
                try:
                    # Get current UTC time
                    current_time = self.get_current_utc_time()
                    
                    # Create QR code
                    qr_img = self.create_qr_code(current_time)
                    
                    # Create frame with QR code and time text
                    frame = self.create_frame_with_text(qr_img, current_time)
                    
                    # Write frame to video
                    out.write(frame)
                    
                    # Log progress every 5 seconds
                    if frame_num % (self.fps * 5) == 0:
                        elapsed_seconds = frame_num // self.fps
                        logger.info(f"Progress: {elapsed_seconds}s / {self.duration_seconds}s ({frame_num}/{self.total_frames} frames)")
                    
                except Exception as e:
                    logger.error(f"Error generating frame {frame_num}: {e}")
                    logger.error(traceback.format_exc())
                    continue
            
            # Release everything
            out.release()
            logger.info(f"Video generation completed: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error generating video: {e}")
            logger.error(traceback.format_exc())
            return False


def main():
    """
    Main function to demonstrate the TimeQRVideoGenerator.
    """
    try:
        logger.info("Starting Time QR Video Generator")
        
        # Create generator instance
        generator = TimeQRVideoGenerator(
            fps=5,
            duration_seconds=180,  # 3 minutes
            qr_size=18,
            border=8,
            video_width=800,
            video_height=600
        )
        
        # Generate video
        success = generator.generate_video("time_qr_video.mp4")
        
        if success:
            logger.info("Video generation completed successfully!")
            print("Video saved as: time_qr_video.mp4")
        else:
            logger.error("Video generation failed!")
            print("Error: Video generation failed. Check logs for details.")
            
    except Exception as e:
        logger.error(f"Error in main: {e}")
        logger.error(traceback.format_exc())
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
