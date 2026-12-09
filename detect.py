import cv2 as cv 
import numpy as np
from brick import Brick

def rescale_img(img):
    h, w = img.shape[:2]
    width = 800
    scale = width / w
    height = int(h * scale)

    dimensions = (width, height)

    return cv.resize(img, dimensions, interpolation=cv.INTER_AREA)

def blur_img(img):
    return cv.GaussianBlur(img, (7,7), 0)

def convert_to_HSV(img):
    return cv.cvtColor(img, cv.COLOR_BGR2HSV)

def show_img(img):
    cv.imshow('Blocks', img)
    cv.waitKey(0)
    cv.destroyAllWindows()

def split_channels(img):
    h,s,v = cv.split(img)
    return s, v

def create_mask(s, v):
    _, maskColor = cv.threshold(s, 75, 255, cv.THRESH_BINARY)
    _, maskDark = cv.threshold(v, 170, 255, cv.THRESH_BINARY_INV)
    mask = cv.bitwise_or(maskColor, maskDark)
    return mask

def clear_contours(contours):
    clear_contours = []
    for c in contours:
        area = cv.contourArea(c)
        if (area > 500):
            clear_contours.append(c)
    return clear_contours        

def draw_contours(img, contours):
    lowest_points = []
    for c in contours:
        loc = cv.minAreaRect(c)
        box = cv.boxPoints(loc)
        box = np.int32(box)
        cv.drawContours(img, [box], 0, (255, 255, 255), 2)

        cx, cy = int(loc[0][0]), int(loc[0][1])
        cv.circle(img, (cx, cy), 5, (0, 0, 255), -1)

        min = tuple(c[c[:, :, 1].argmax()][0])
        lowest_points.append(min)
        
    return img, lowest_points


def detect(img):    
    small = rescale_img(img)
    blur = blur_img(small)
    hsv = convert_to_HSV(blur)
    s, v = split_channels(hsv)
    mask = create_mask(s, v)
    contours, _ = cv.findContours(mask, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)
    print(f'{len(contours)} brick(s) found!')
    contours = clear_contours(contours)
    small, lowest_poits = draw_contours(small, contours)
    show_img(small)

# read img
img = cv.imread('./images/img3.jpg')

# detect LEGO bricks
detect(img)    