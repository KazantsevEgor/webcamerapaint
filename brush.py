import cv2

import models

cap=cv2.VideoCapture(0)
capture = models.Capture(cap)
capture.processing_web()

