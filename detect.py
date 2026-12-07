import cv2 as cv 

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

def detect(img):    
    img = rescaleFrame(img)
    img = blurImg(img)
    img = convertToHSV(img)
    showImg(img)

# read img
img = cv.imread('./images/img1.jpg')

# detect LEGO bricks
detect(img)    