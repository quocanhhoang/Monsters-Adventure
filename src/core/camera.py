# src/core/camera.py
from src.core.settings import (
    WIDTH,
    HEIGHT,
)

class Camera:
    def __init__(self):
        self.x = 0
        self.y = 0

    def update(self, target, map_width, map_height):
        self.x = target.x - WIDTH // 2
        self.y = target.y - HEIGHT // 2

        # Giới hạn camera trong map
        self.x = max(0, min(self.x, map_width - WIDTH))
        self.y = max(0, min(self.y, map_height - HEIGHT))

        # print("Camera: ", self.x, self.y)