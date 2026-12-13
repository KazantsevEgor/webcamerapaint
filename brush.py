
import cv2
import numpy as np
import models
center_draw = []
doubleclicked_color = []
def findObjectColor(event, x: int, y: int, flags, params):
    if event == cv2.EVENT_LBUTTONDBLCLK:
        doubleclicked_color.append(params[y,x])

def createBinaryMask(object_color: np.ndarray, frame):
    pixel_array = np.uint8([[object_color]])
    mask = None
    hsv_color = cv2.cvtColor(pixel_array, cv2.COLOR_BGR2HSV)
    hue = hsv_color[0,0,0]
    frame_hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    frame_hsv = cv2.GaussianBlur(frame_hsv, (15,15), 0)
    if hue < 16 or hue > 164:
        mask = cv2.bitwise_or(
            cv2.inRange(frame_hsv, np.array([0,100,100]), np.array([15,255,255])),
            cv2.inRange(frame_hsv, np.array([165,100,100]),np.array([179,255,255]))
        )
    else: 
        hue-=15
        near_center = 30*(hue//30+1)
        print(near_center)
        mask = cv2.inRange(frame_hsv, np.array([near_center-15, 100,100]), np.array([near_center+15, 255, 255]))
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((15,15)))
    cv2.imshow("Binary", mask)
    return mask

def get_contour(mask):
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    center_x, center_y = None, None
    if len(contours)>0:
        max_contour = max(contours, key=cv2.contourArea)
        x,y,w,h = cv2.boundingRect(max_contour)
        center_x, center_y = x+w//2, y+h//2
    return center_x, center_y
    

def processing_web():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise ConnectionError("Не удалось получить доступ к веб-камере")
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Доступ к веб-камере завершен")
            break
        
  
        key = cv2.waitKey(1) & 0xFF
        if key==ord('q'):
            break

       
        if len(doubleclicked_color) != 0:
            mask = createBinaryMask(doubleclicked_color[-1], frame)
            center_x, center_y = get_contour(mask)
            center_draw.append([center_x, center_y])

        for x,y in center_draw:
            cv2.circle(frame, (x,y), 15, (255,255,255), -1)
        cv2.imshow("Web-camera", frame)
        cv2.setMouseCallback("Web-camera", findObjectColor, frame)
    cv2.destroyAllWindows()
    cap.release()
processing_web()