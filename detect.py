import cv2 as cv
import numpy as np
import math
from brick import Brick

# Image processing
TARGET_WIDTH = 800      # width in px every frame is resized to
MIN_AREA = 500          # minimal contour area in px to count as a brick
S_THRESHOLD = 75        # saturation threshold separating bricks from the floor

# Camera
FOV = 53.5              # horizontal field of view in degrees (Pi Camera v1)

# Drawing
BLACK = (0, 0, 0)
RED = (0, 0, 255)

def rescale_img(img):
    h, w = img.shape[:2]
    if w == TARGET_WIDTH:
        return img

    scale = TARGET_WIDTH / w
    dimensions = (TARGET_WIDTH, int(h * scale))

    return cv.resize(img, dimensions, interpolation=cv.INTER_AREA)

def blur_img(img):
    return cv.GaussianBlur(img, (7, 7), 0)

def convert_to_HSV(img):
    return cv.cvtColor(img, cv.COLOR_BGR2HSV)

def get_saturation(hsv):
    return hsv[:, :, 1]

def create_mask(s):
    _, mask = cv.threshold(s, S_THRESHOLD, 255, cv.THRESH_BINARY)
    return mask

def clear_contours(contours):
    return [c for c in contours if cv.contourArea(c) > MIN_AREA]

def angle_to_brick(x, width):
    '''Horizontal angle in degrees to pixel column x; negative = left, positive = right.'''
    f_x = (width / 2) / math.tan(math.radians(FOV) / 2)
    alpha = math.atan((x - width / 2) / f_x)
    return math.degrees(alpha)

def detect_bricks(contours, width):
    bricks = []
    for c in contours:
        loc = cv.minAreaRect(c)
        box = np.int32(cv.boxPoints(loc))

        cx, cy = int(loc[0][0]), int(loc[0][1])
        bottom = tuple(int(v) for v in c[c[:, :, 1].argmax()][0])
        area = cv.contourArea(c)
        angle = angle_to_brick(cx, width)

        bricks.append(Brick((cx, cy), bottom, area, box, angle))

    return bricks

def get_nearest(bricks):
    '''The camera looks forward and down, so the lowest brick in the image is the nearest.'''
    if not bricks:
        return None
    return max(bricks, key=lambda b: b.bottom[1])

def draw_bricks(img, bricks):
    for b in bricks:
        cv.drawContours(img, [b.box], 0, BLACK, 2)
        cv.circle(img, b.center, 5, RED, -1)
        cv.putText(img, str(round(b.angle)), b.center, cv.FONT_HERSHEY_TRIPLEX, 1.0, BLACK, 1)
    return img

def detect(frame):
    '''Detect bricks in a BGR frame. Coordinates refer to the frame rescaled by rescale_img.'''
    small = rescale_img(frame)
    blur = blur_img(small)
    hsv = convert_to_HSV(blur)
    s = get_saturation(hsv)
    mask = create_mask(s)
    contours, _ = cv.findContours(mask, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)
    contours = clear_contours(contours)
    return detect_bricks(contours, small.shape[1])

def show_img(img):
    cv.imshow('Bricks', img)
    cv.waitKey(0)
    cv.destroyAllWindows()

if __name__ == "__main__":
    img = cv.imread('./images/img3.jpg')
    bricks = detect(img)
    detected = draw_bricks(rescale_img(img), bricks)
    print(f'{len(bricks)} brick(s) found!')
    show_img(detected)
