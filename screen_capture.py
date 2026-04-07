from PIL import ImageGrab
import cv2
import numpy as np

def capture_region(region):
    x, y, w, h = region
    img = ImageGrab.grab(bbox=(x, y, x+w, y+h))
    img = np.array(img)
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)