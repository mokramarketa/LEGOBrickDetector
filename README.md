# LEGO Brick Detector

Computer-vision module that finds LEGO Duplo bricks in a camera image and tells
a robot **which brick is the nearest, which way to turn, how far it is and what
color it is**.

It is the vision part of a cleaning robot for the Robogames competition
(category *Robot uklízeč*),
built as a student project at MFF UK. The robot runs on a **Raspberry Pi** with
a **Pi Camera v1**; the actual driving and stopping logic lives in the
competition repository; this repo contains only the vision part.

The approach is classical computer vision with OpenCV, no machine learning:
Duplo bricks are strongly colored and the arena floor is light, so color
segmentation is fast, explainable and runs in real time on the Pi.

## Features

- detection of bricks in a single image, a video file or a live camera stream
- selection of the **nearest brick** (the one lowest in the image)
- **horizontal angle** to each brick, computed from the camera field of view
- **color** classification (red, yellow, green, blue, brown, …)
- **distance estimate** from the camera to the brick on the floor
- **drive direction** for the wheels, pointing at the nearest brick
- debug view with boxes, colors, angles and distances drawn over the frame

## How it works

```
frame -> rescale -> blur -> HSV -> saturation mask -> contours -> bricks
bricks -> angle, distance, color -> nearest brick -> drive direction
```

1. **Rescale.** The frame is resized to a fixed width (`TARGET_WIDTH`, 800 px),
   so the thresholds and the geometry do not depend on the camera resolution.
2. **Blur.** A Gaussian blur removes noise and the texture of the studs.
3. **Saturation mask.** In HSV color space the white or grey floor has low
   saturation, while bricks are highly saturated. A threshold on the S channel
   (`S_THRESHOLD`) separates bricks from the background.
4. **Contours.** External contours of the mask are found; contours smaller
   than `MIN_AREA` are discarded as noise.
5. **Brick properties.** For every contour the detector computes:
   - the **rotated bounding box** and **center** (`cv.minAreaRect`),
   - the **bottom point**, the lowest pixel of the contour, where the brick
     touches the floor,
   - the **angle**: with a pinhole camera model the focal length in pixels is
     `f = (W / 2) / tan(FOV / 2)` and the angle to a pixel column `x` is
     `atan((x − W / 2) / f)`. Negative means left, positive means right,
   - the **color**: the median hue of the brick pixels, mapped to a color name,
   - the **distance**: the bottom point lies on the floor, so knowing the
     camera height and tilt, the ray through that pixel is intersected with
     the floor plane.
6. **Nearest brick.** The camera looks forward and down, so the brick whose
   bottom point is lowest in the image is the closest one.
7. **Drive direction.** From the angle to the nearest brick a velocity vector
   `(v_x, v_y, ω)` for the wheels is computed.

## Installation

Requires Python 3.9+.

```bash
git clone <this repository>
cd LEGOBrickDetector
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

Run the detector on a sample image:

```bash
python detect.py --image images/img3.jpg
```

on a video file:

```bash
python detect.py --video videos/bricks_cropped.mp4
```

or on a live camera (device index 0):

```bash
python detect.py --camera 0
```

A window shows the detected bricks; press `q` to quit. For every frame the
nearest brick and the drive direction are printed to the console.

The detector can also be used as a library:

```python
import cv2 as cv
from detect import detect, get_nearest

frame = cv.imread("images/img3.jpg")
bricks = detect(frame)
nearest = get_nearest(bricks)
if nearest:
    print(nearest.color, round(nearest.angle), nearest.distance)
```

## Configuration

All tunable constants are at the top of `detect.py`:

| Constant         | Meaning                                           |
|------------------|---------------------------------------------------|
| `TARGET_WIDTH`   | width in px the frame is resized to               |
| `MIN_AREA`       | minimal contour area in px to count as a brick    |
| `S_THRESHOLD`    | saturation threshold separating bricks from floor |
| `FOV`            | horizontal field of view of the camera in degrees |
| `CAMERA_HEIGHT`  | height of the camera above the floor              |
| `CAMERA_TILT`    | downward tilt of the camera in degrees            |

`FOV = 53.5` matches the Pi Camera v1. `CAMERA_HEIGHT` and `CAMERA_TILT` are
placeholders until the robot is built; distances are only as accurate as
these two values.

### Camera resolution

On the Raspberry Pi the live loop asks the camera for an 800×600 frame
directly (`FRAME_WIDTH`, `FRAME_HEIGHT` in `camera.py`). Letting the camera
scale the image is much cheaper than resizing a full-resolution frame on the
Pi's CPU, and `rescale_img` then has nothing to do.

Use a 4:3 resolution: on the Pi Camera v1 the 4:3 modes (e.g. 1296×972,
640×480) cover the full field of view, while 1920×1080 is cropped from the
center of the sensor, which would make the computed angles wrong.

## Project structure

```
.
├── detect.py         # detection pipeline, angle, color, distance, drawing, CLI
├── brick.py          # Brick class holding the properties of a detected brick
├── camera.py         # live camera loop printing the drive direction
├── images/           # sample photos of Duplo bricks
├── videos/           # sample videos (not tracked by git)
└── requirements.txt
```

## Limitations

- The floor must be light and unsaturated; colorful backgrounds or other
  colorful objects are detected as bricks.
- Bricks that touch each other in the image merge into one contour.
- Distance assumes a flat floor and a correctly measured camera height and tilt.
- Color thresholds are tuned for the lighting in the sample photos.

## Status

- [x] brick detection (saturation mask + contours)
- [x] angle to brick
- [x] nearest brick and drive direction
- [ ] color classification
- [ ] distance estimate
- [ ] unified command-line interface
- [ ] tuning on the real robot (camera height, tilt, lighting)
