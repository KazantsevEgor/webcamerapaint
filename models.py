import enum

import cv2
import numpy as np


class Color(enum.Enum):
    RED = np.array([0,0,255])
    GREEN = np.array([0,255,0])
    BLUE = np.array([255,0,0])
    BLACK = np.array([0,0,0])
    WHITE = np.array([255,255,255])


class Image:
    def __init__(self, image_path: str):
        self.image_path = image_path,
        self.img = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)
        if self.img is None:
            raise FileNotFoundError("ERROR 404")
        self.height = self.img.shape[0]
        self.width = self.img.shape[1]
        self.channels = 2 if len(self.img.shape) == 2 else self.img.shape[2]


class Brush:
    def __init__(self):
        self.color: Color = Color.BLACK
        self.size: int = 3