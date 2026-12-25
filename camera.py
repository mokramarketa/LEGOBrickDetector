import cv2 as cv
import math

from detect import detect, draw_bricks, get_nearest, rescale_img

CAMERA_INDEX = 0
# Ask the camera for a small 4:3 frame directly: cheaper than resizing on the Pi,
# and 4:3 modes of the Pi Camera v1 keep the full field of view.
FRAME_WIDTH = 800
FRAME_HEIGHT = 600

SPEED = 10

def drive(bricks):
    '''Velocity (v_x, v_y, omega) towards the nearest brick, or None if there is none.

    v_x points forward, v_y to the left (a positive angle means the brick is on the right).
    '''
    b = get_nearest(bricks)
    if b is None:
        return None
    v_x = SPEED * math.cos(math.radians(b.angle))
    v_y = -SPEED * math.sin(math.radians(b.angle))
    return (round(v_x), round(v_y), 0)

def open_camera(index=CAMERA_INDEX):
    capture = cv.VideoCapture(index)
    capture.set(cv.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
    capture.set(cv.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
    return capture

if __name__ == "__main__":
    capture = open_camera()

    while True:
        ret, frame = capture.read()
        if not ret:
            break

        bricks = detect(frame)
        print(drive(bricks))

        cv.imshow('Camera', draw_bricks(rescale_img(frame), bricks))
        if cv.waitKey(20) & 0xFF == ord('q'):
            break

    capture.release()
    cv.destroyAllWindows()
