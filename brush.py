import models
import cv2

cap=cv2.VideoCapture(0)
capture = models.Capture(cap)
capture.processing_web()

