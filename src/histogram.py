"""Histogram processing written with NumPy."""
import cv2
import numpy as np


def equalize_numpy(image):
    image = np.asarray(image, dtype=np.uint8)
    counts = np.bincount(image.ravel(), minlength=256)
    normalized = counts / image.size
    cdf = np.cumsum(normalized)
    occupied = np.flatnonzero(counts)
    mapping = np.arange(256, dtype=np.uint8)
    if occupied.size > 1:
        cdf_min = cdf[occupied[0]]
        scaled = (cdf - cdf_min) / (1.0 - cdf_min)
        mapping = np.rint(np.clip(scaled, 0, 1) * 255).astype(np.uint8)
    output = mapping[image]
    return output, counts, normalized, cdf, mapping


def equalize_opencv(image):
    return cv2.equalizeHist(np.asarray(image, dtype=np.uint8))


def histogram(image):
    counts = np.bincount(np.asarray(image, dtype=np.uint8).ravel(), minlength=256)
    return counts, counts / counts.sum()
