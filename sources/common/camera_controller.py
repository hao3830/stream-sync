import os
import cv2
import numpy as np

from typing import List, Tuple
from datetime import datetime
from sources.common.streamer import Streamer
from sources.schema.camera import Camera
from sources.utils.config_utils import get_config_by_file_name

config = get_config_by_file_name("cameras")

class CamerasManager:
    def __init__(
        self,
        thumbnail_path: str,
        batch_size: int = 4,
        loop=None,
    ):
        """
        Initialize cameras manager

        Args:
            batch_size (int, optional): batch size. Defaults to 4.
        """
        self.thumbnail_path = thumbnail_path
        os.makedirs(self.thumbnail_path, exist_ok=True)

        self.batch_size = batch_size
        self.cameras = self.setup_cameras_info(loop)

        self.idx = 0
        

    def setup_cameras_info(self, loop) -> List[Camera]:
        cameras = []
        for camera_name in config.cameras:
            streamer = Streamer(
                rtsp=config.cameras[camera_name].rtsp,
                fps=config.cameras[camera_name].fps,
                width=config.cameras[camera_name].width,
                height=config.cameras[camera_name].height,
            )
            streamer._start(loop)
            camera = Camera(
                streamer=streamer,
                camera_name=camera_name,
                url=config.cameras.rtsp,
            )
            cameras.append(camera)
        return cameras

    async def get(self) -> List[List[Tuple[Camera, np.ndarray]]]:
        """
        Get batch of cameras

        Returns:
            List[List[Tuple[Camera,np.ndarray]]]: batch of cameras
        """
        frames = []

        for camera in self.cameras:
            frame = camera.streamer.get_frame()
            camera.status = camera.streamer.status  # Update camera status
            if frame is not None:
                frames.append((camera, frame))
                
                camera_path = os.path.join(self.thumbnail_path, camera.camera_name)
                os.makedirs(camera_path, exist_ok=True)
                cv2.imwrite(os.path.join(camera_path, f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{self.idx}.jpg"), frame)
                

        self.idx += 1

        if self.idx >= 10**5:
            self.idx = 0

        
        batch = [
            frames[i : i + self.batch_size]
            for i in range(0, len(frames), self.batch_size)
        ]

        return batch
