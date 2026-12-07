import cv2 as cv 

# read img
img = cv.imread('./images/img1.jpg')

def showImg(img):
    cv.imshow('Blocks', img)
    cv.waitKey(0)

showImg(img)