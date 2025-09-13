"""
Quick test version of the Time QR Video Generator - 10 seconds duration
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


def create_test_video():
    """Create a 10-second test video with time-based QR codes."""
    try:
        logger.info("Creating 10-second test video")
        
        # Video parameters
        fps = 30
        duration_seconds = 10
        total_frames = fps * duration_seconds
        video_width = 800
        video_height = 600
        
        # QR code parameters
        qr_size = 18
        border = 8
        
        # Create video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(
            "test_time_qr.mp4", 
            fourcc, 
            fps, 
            (video_width, video_height)
        )
        
        if not out.isOpened():
            logger.error("Error: Could not open video writer")
            return False
        
        # Generate frames
        for frame_num in range(total_frames):
            try:
                # Get current UTC time with milliseconds
                utc_now = datetime.now(timezone.utc)
                current_time = utc_now.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3] + " UTC"
                
                # Create QR code
                qr = qrcode.QRCode(
                    version=None,
                    error_correction=ERROR_CORRECT_H,
                    box_size=qr_size,
                    border=border
                )
                qr.add_data(current_time)
                qr.make(fit=True)
                qr_img = qr.make_image(fill_color="black", back_color="white")
                
                # Ensure QR code is in RGB mode
                if qr_img.mode != 'RGB':
                    qr_img = qr_img.convert('RGB')
                
                # Create frame
                frame = Image.new('RGB', (video_width, video_height), 'white')
                
                # Calculate position to center the QR code
                qr_width, qr_height = qr_img.size
                qr_x = (video_width - qr_width) // 2
                qr_y = (video_height - qr_height - 60) // 2
                
                # Paste QR code onto frame
                frame.paste(qr_img, (qr_x, qr_y, qr_x + qr_width, qr_y + qr_height))
                
                # Add time text
                draw = ImageDraw.Draw(frame)
                try:
                    font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 24)
                except (OSError, IOError):
                    font = ImageFont.load_default()
                
                # Calculate text position
                text_bbox = draw.textbbox((0, 0), current_time, font=font)
                text_width = text_bbox[2] - text_bbox[0]
                text_x = (video_width - text_width) // 2
                text_y = qr_y + qr_height + 20
                
                # Draw text
                draw.text((text_x, text_y), current_time, fill='black', font=font)
                
                # Convert to OpenCV format and write frame
                frame_cv = cv2.cvtColor(np.array(frame), cv2.COLOR_RGB2BGR)
                out.write(frame_cv)
                
                # Log progress
                if frame_num % (fps * 2) == 0:  # Every 2 seconds
                    elapsed_seconds = frame_num // fps
                    logger.info(f"Progress: {elapsed_seconds}s / {duration_seconds}s ({frame_num}/{total_frames} frames)")
                
            except Exception as e:
                logger.error(f"Error generating frame {frame_num}: {e}")
                continue
        
        # Release video writer
        out.release()
        logger.info("Test video generation completed: test_time_qr.mp4")
        return True
        
    except Exception as e:
        logger.error(f"Error creating test video: {e}")
        logger.error(traceback.format_exc())
        return False


if __name__ == "__main__":
    success = create_test_video()
    if success:
        print("✅ Test video created successfully: test_time_qr.mp4")
    else:
        print("❌ Test video creation failed")
