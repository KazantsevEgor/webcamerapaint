import enum

import numpy as np


class Brush:
    def __init__(self, selfcolor, color2draw):
        self.selfcolor = selfcolor
        self.color2draw = color2draw
        self.size: int = 3

class Point:
    def __init__(self, brush: Brush, x: int, y: int):
        self.brush = brush
        self.center = (x,y)