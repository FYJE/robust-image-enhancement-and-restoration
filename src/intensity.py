"""Intensity transforms for 8-bit grayscale images."""
import numpy as np


def gamma_transform(image, gamma):
    if gamma <= 0:
        raise ValueError("Gamma must be greater than zero.")
    values = np.asarray(image, dtype=np.float32) / 255.0
    return np.rint(np.clip(values ** gamma, 0, 1) * 255).astype(np.uint8)


def contrast_stretch(image):
    values = np.asarray(image, dtype=np.float32)
    low, high = float(values.min()), float(values.max())
    if high == low:
        return np.zeros_like(values, dtype=np.uint8)
    stretched = (values - low) * (255.0 / (high - low))
    return np.rint(np.clip(stretched, 0, 255)).astype(np.uint8)
