import asyncio

from sources.constants.common import CAMERAS_DELAY
from sources.common.camera_controller import CamerasManager

async def main():
    loop = asyncio.get_event_loop()
    
    cameras_manager = CamerasManager(
        thumbnail_path="./thumbnails",
        loop=loop,
    )

    while True:
        frames = await cameras_manager.get()

        if not frames:
            await asyncio.sleep(CAMERAS_DELAY)
            continue
            
        print(f"[INFO] GET {len(frames)} FRAMES")

if __name__ == "__main__":
    asyncio.run(main())
    