from sources.schema.base import BaseModel
from sources.common.streamer import Streamer

class Camera(BaseModel):
    url: str
    camera_name: str
    streamer: Streamer
    status: bool = False