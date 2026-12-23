
#This file prepares both signatures for comparison. It converts them into grayscale, removes noise, and standardises their dimensions.
import cv2
import numpy as np


def preprocess_signature(image_path, size=(400, 150)):
    image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)

    if image is None:
        raise ValueError("Unable to read signature image.")

    # Remove noise
    image = cv2.GaussianBlur(image, (3, 3), 0)

    # Convert to binary image
    _, binary = cv2.threshold(
        image, 0, 255,
        cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
    )

    # Find the handwritten signature area
    points = cv2.findNonZero(binary)

    if points is None:
        raise ValueError("No signature detected in image.")

    x, y, w, h = cv2.boundingRect(points)

    cropped = binary[y:y+h, x:x+w]

    # Preserve aspect ratio
    target_width, target_height = size

    scale = min(
        (target_width - 20) / w,
        (target_height - 20) / h
    )

    new_width = max(1, int(w * scale))
    new_height = max(1, int(h * scale))

    resized = cv2.resize(
        cropped,
        (new_width, new_height),
        interpolation=cv2.INTER_AREA
    )

    canvas = np.zeros(
        (target_height, target_width),
        dtype=np.uint8
    )

    x_offset = (target_width - new_width) // 2
    y_offset = (target_height - new_height) // 2

    canvas[
        y_offset:y_offset+new_height,
        x_offset:x_offset+new_width
    ] = resized

    return canvas
