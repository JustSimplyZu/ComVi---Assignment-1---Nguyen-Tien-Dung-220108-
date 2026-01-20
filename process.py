import cv2
import numpy as np

def apply_filters(frame):
    if frame is None:
        return None

    # 1. Convert to grayscale
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # 2. Gentle blur (important for Canny)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    # 3. Adaptive threshold calculation  ← THIS IS THE NEW PART
    v = np.median(blurred)
    lower = int(max(0, 0.001 * v))
    upper = int(min(255, 0.3 * v))

    # 4. Canny with adaptive thresholds
    edges = cv2.Canny(blurred, lower, upper)

    return edges
