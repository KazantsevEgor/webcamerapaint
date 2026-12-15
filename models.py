import cv2
import numpy as np


class Capture:
    def __init__(self, capture: cv2.VideoCapture):
        self.cap = capture
        self.doubleclicked_color = None
        self.width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.draw_frame = np.zeros((self.height, self.width), np.uint8)
        
    @staticmethod
    def createBinaryMask(object_color: np.ndarray, frame):
        pixel_array = np.uint8([[object_color]])
        mask = None
        hsv_color = cv2.cvtColor(pixel_array, cv2.COLOR_BGR2HSV)
        hue = hsv_color[0,0,0]
        frame_hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        frame_hsv = cv2.GaussianBlur(frame_hsv, (25,25), 0)
        if hue < 16 or hue > 164:
            mask = cv2.bitwise_or(
                cv2.inRange(frame_hsv, np.array([0,70,70]), np.array([15,200, 200])),
                cv2.inRange(frame_hsv, np.array([165,70,70]),np.array([179,200,200]))
            )
        else: 
            hue-=15
            near_center = 30*(hue//30+1)
            print(near_center)
            mask = cv2.inRange(frame_hsv, np.array([near_center-7, 70, 70]), np.array([near_center+8, 200, 200]))
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((35,35), np.uint8))
        cv2.imshow("Binary", mask)
        return mask

    def get_capture(self):
        return self.cap

    def clean_cap(self):
        self.draw_frame = np.zeros((self.height, self.width), np.uint8)

    def findObjectColor(self, event, x: int, y: int, flags, params):
        if event == cv2.EVENT_LBUTTONDBLCLK:
            self.doubleclicked_color = params[y,x]
            roi = params[y-15:y+15, x-15:x+15].copy()
            roi = cv2.GaussianBlur(roi, (7,7), 0)
            self.doubleclicked_color = roi[15, 15]

    @staticmethod
    def get_contour(mask):
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        center_x, center_y = None, None
        if len(contours)>0:
            max_contour = max(contours, key=cv2.contourArea)
            x,y,w,h = cv2.boundingRect(max_contour)
            center_x, center_y = x+w//2, y+h//2
        return center_x, center_y

    def processing_web(self):
        capture = self.get_capture()
        
        if not capture.isOpened():
            raise ConnectionError("Не удалось получить доступ к веб-камере")
        while True:
            ret, frame = capture.read()
            if not ret:
                print("Доступ к веб-камере завершен")
                break

            key = cv2.waitKey(1) & 0xFF
            if key==ord('q'):
                break
            if key==ord('c') or key==ord('C'):
                self.clean_cap()

            if self.doubleclicked_color is None:
                cv2.putText(frame, "КЛИКНИТЕ НА ОСНОВНОЙ ЦВЕТ КИСТИ", (self.width//2 - 100, 40), cv2.FONT_HERSHEY_PLAIN, 1, (255,255,255), 1)
            else:
                brush = Brush(self.doubleclicked_color, (255,255,255))
                mask = self.createBinaryMask(brush.selfcolor, frame)
                center_x, center_y = self.get_contour(mask)
                point = Point(brush, center_x, center_y, radius=2)
                point.draw(self.draw_frame)
                frame = cv2.bitwise_or(frame, self.draw_frame)
            cv2.imshow("Web-camera", frame)
            cv2.setMouseCallback("Web-camera", self.findObjectColor, frame)
        cv2.destroyAllWindows()
        capture.release()

class Brush:
    def __init__(self, selfcolor: tuple[int, int, int], color2draw: tuple[int, int, int]):
        self.selfcolor = selfcolor
        self.color2draw = color2draw
        self.size: int = 3


class Point:
    def __init__(self, brush: Brush, x: int, y: int, radius: int):
        self.brush = brush
        self.center = (x,y)
        self.radius = radius

    def draw(self, draw):
        cv2.circle(draw, self.center, self.radius, self.brush.color2draw, -1)