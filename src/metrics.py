"""Full-reference metrics for aligned grayscale images."""
import cv2
import numpy as np
from skimage.metrics import structural_similarity


def mse(reference, result):
    reference, result = np.asarray(reference, np.float64), np.asarray(result, np.float64)
    if reference.shape != result.shape:
        raise ValueError("Images must have the same shape.")
    return float(np.mean((reference - result) ** 2))


def psnr(reference, result):
    error = mse(reference, result)
    return float("inf") if error == 0 else float(10 * np.log10(255.0 ** 2 / error))


def ssim(reference, result):
    reference, result = np.asarray(reference), np.asarray(result)
    if reference.shape != result.shape:
        raise ValueError("Images must have the same shape.")
    return float(structural_similarity(reference, result, data_range=255))


def synthetic_degradation(clean, kind, seed=0, strength=0.05, blur_size=5):
    rng = np.random.default_rng(seed)
    values = np.asarray(clean, dtype=np.float32)
    if kind == "gaussian_noise":
        output = values + rng.normal(0, strength * 255, values.shape)
    elif kind == "salt_pepper":
        output = values.copy()
        mask = rng.random(values.shape)
        output[mask < strength / 2] = 0
        output[mask > 1 - strength / 2] = 255
    elif kind == "uneven_illumination":
        y, x = np.mgrid[-1:1:complex(values.shape[0]), -1:1:complex(values.shape[1])]
        field = np.clip(1 - strength * (x * x + y * y), 0.25, 1.0)
        output = values * field
    elif kind == "blur":
        if blur_size < 3 or blur_size % 2 == 0:
            raise ValueError("Blur size must be odd and at least 3.")
        return cv2.GaussianBlur(values, (blur_size, blur_size), 0).astype(np.uint8)
    else:
        raise ValueError(f"Unknown degradation: {kind}")
    return np.rint(np.clip(output, 0, 255)).astype(np.uint8)
