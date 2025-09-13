import os
import cv2
import time
from threading import Thread

class Streamer:
    def __init__(self, rtsp, fps, width, height):
        self.rtsp = rtsp
        self.fps = fps
        self.width = width
        self.height = height
        
        self.frame = None
        self.status = False
        self._is_reconnecting = False
        self._start_reconnect = None
        self._reconnect_time_range_threshold = 5  # 5s camera reconnect threshold
        
        
    def _start(self, loop):
        self.cap = cv2.VideoCapture(self.rtsp)
        
        t = Thread(target=self._stream, daemon=True)
        t.start()

    def _stop(self):
        self.cap.release()
        self.status = False
        self._is_reconnecting = False
        self._start_reconnect = None
    
    def _stream(self):
        """
        Stream frames from camera
        """
        while True:
            try:
                ret, frame = self.cap.read()
                
                if (
                    self._is_reconnecting
                    and time.time() - self._start_reconnect
                    >= self._reconnect_time_range_threshold
                ):
                    self.status = False
                    
                if ret:
                    self._is_reconnecting = False
                    
                    if self.resolution is not None:
                        frame = cv2.resize(frame, (self.width, self.height))
                    
                    # draw timestamp on right bottom corner SG time zone
                    frame = self._draw(frame) 
                    # self.frame_queue.put(frame)
                    self.frame = frame
                    self.status = True
                else:
                    # logger.warning(f"Cannot read frame {self.rtsp}, retrying in 5s...")
                    # await asyncio.sleep(5)
                    self.frame = None
                    time.sleep(5)
                    print("Cannot read frame, retrying in 5s...")
                    self._is_reconnecting = True
                    self._start_reconnect = time.time()
                    self.cap = cv2.VideoCapture(self.rtsp)

                #await asyncio.sleep(0.1)
            except Exception as e:
                print(e)
                self.frame = None
                time.sleep(3)
                #self.cap = cv2.VideoCapture(self.rtsp)
                #await asyncio.sleep(3)
    
    def get_frame(self):
        """
        Get frame from queue

        Returns:
            Union[np.ndarray, None]: frame
        """
        return self.frame