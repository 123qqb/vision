import cv2
import numpy as np


def extract_image(data):
    if data is None:
        return None
    if isinstance(data, np.ndarray):
        return data
    if isinstance(data, dict):
        image = data.get("image")
        if isinstance(image, np.ndarray):
            return image
    return None


def gray_image(image):
    if image is None:
        return None
    if len(image.shape) == 2:
        return image
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)


def output_packet(image=None, **kwargs):
    packet = dict(kwargs)
    if image is not None:
        packet["image"] = image
    return packet


def odd(value, minimum=1):
    value = max(minimum, int(value))
    return value if value % 2 else value + 1


def scalar_from_data(data):
    if isinstance(data, (int, float)):
        return float(data)
    if not isinstance(data, dict):
        return 0.0

    for key in ("value", "area", "count", "blob_count", "match_count"):
        value = data.get(key)
        if isinstance(value, (int, float)):
            return float(value)

    blobs = data.get("blobs")
    if isinstance(blobs, list):
        return float(len(blobs))

    matches = data.get("matches")
    if isinstance(matches, list):
        return float(len(matches))

    return 0.0
