import cv2 as cv 

# read img
img = cv.imread('./images/img1.jpg')

def rescaleFrame(img):
    frame = img.shape
    width = 800
    scale = width / frame[1]
    height = int(frame[0] * scale)

    dimensions = (width, height)

    return cv.resize(img, dimensions, interpolation=cv.INTER_AREA)

def showImg(img):
    cv.imshow('Blocks', img)
    cv.waitKey(0)
    
showImg(img)
img = rescaleFrame(img)
showImg(img)