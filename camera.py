"""Optional camera adapter; disabled unless CAMERA_URL is configured locally."""
import os

import cv2


class VideoCamera:
    def __init__(self):
        source = os.getenv("CAMERA_URL")
        self.video = cv2.VideoCapture(source) if source else None

    def __del__(self):
        if self.video is not None:
            self.video.release()

    def get_frame(self):
        if self.video is None or not self.video.isOpened():
            return None
        success, image = self.video.read()
        if not success:
            return None
        ok, jpeg = cv2.imencode(".jpg", image)
        return jpeg.tobytes() if ok else None
