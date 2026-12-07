import cv2 as cv 
import numpy as np

def rescaleFrame(img):
    frame = img.shape
    width = 800
    scale = width / frame[1]
    height = int(frame[0] * scale)

    dimensions = (width, height)

    return cv.resize(img, dimensions, interpolation=cv.INTER_AREA)

def blurImg(img):
    return cv.GaussianBlur(img, (7,7), 0)

def convertToHSV(img):
    return cv.cvtColor(img, cv.COLOR_BGR2HSV)

def showImg(img):
    cv.imshow('Blocks', img)
    cv.waitKey(0)
    cv.destroyAllWindows()

def splitChanels(img):
        blank = np.zeros(img.shape[:2], dtype='uint8')

        h,s,v = cv.split(img)

        return s, v

def createMask(s, v):
    threshold, mask1 = cv.threshold(s, 75, 255, cv.THRESH_BINARY)
    threshold, mask2 = cv.threshold(v, 170, 255, cv.THRESH_BINARY_INV)
    mask = cv.bitwise_or(mask1, mask2)
    showImg(mask)
    return mask

def detect(img):    
    img = rescaleFrame(img)
    img = blurImg(img)
    showImg(img)
    img = convertToHSV(img)
    s, v = splitChanels(img)
    mask = createMask(s, v)
    contours, hierarchies = cv.findContours(mask, cv.RETR_LIST, cv.CHAIN_APPROX_SIMPLE)
    print(f'{len(contours)} brick(s) found!')

# read img
img = cv.imread('./images/img3.jpg')

# detect LEGO bricks
detect(img)    