"""Spatial filters, including a direct NumPy convolution implementation."""
import time

import cv2
import numpy as np


def validate_kernel_size(size):
    if size < 1 or size % 2 == 0:
        raise ValueError("Kernel size must be a positive odd number.")


def convolve_numpy(image, kernel, border="replicate"):
    """Correlate each kernel with an image neighborhood; replicate borders."""
    image = np.asarray(image, dtype=np.float32)
    kernel = np.asarray(kernel, dtype=np.float32)
    if kernel.ndim != 2 or kernel.shape[0] % 2 == 0 or kernel.shape[1] % 2 == 0:
        raise ValueError("Kernel dimensions must be odd.")
    if border == "replicate":
        padded = np.pad(image, ((kernel.shape[0] // 2,) * 2,
                                (kernel.shape[1] // 2,) * 2), mode="edge")
    elif border == "zero":
        padded = np.pad(image, ((kernel.shape[0] // 2,) * 2,
                                (kernel.shape[1] // 2,) * 2), mode="constant")
    else:
        raise ValueError("Border must be 'replicate' or 'zero'.")
    result = np.empty_like(image)
    kernel = np.flip(kernel, axis=(0, 1))
    for row in range(image.shape[0]):
        for col in range(image.shape[1]):
            neighborhood = padded[row:row + kernel.shape[0], col:col + kernel.shape[1]]
            result[row, col] = np.sum(neighborhood * kernel)
    return result


def mean_kernel(size):
    validate_kernel_size(size)
    return np.full((size, size), 1.0 / (size * size), dtype=np.float32)


def gaussian_kernel(size, sigma):
    validate_kernel_size(size)
    if sigma <= 0:
        raise ValueError("Sigma must be greater than zero.")
    axis = np.arange(size, dtype=np.float32) - size // 2
    xx, yy = np.meshgrid(axis, axis)
    kernel = np.exp(-(xx * xx + yy * yy) / (2 * sigma * sigma))
    return (kernel / kernel.sum()).astype(np.float32)


def apply_spatial(image, method="Gaussian", size=3, sigma=1.0, amount=1.0):
    image = np.asarray(image, dtype=np.uint8)
    validate_kernel_size(size)
    if method == "Mean":
        result = cv2.filter2D(image, cv2.CV_32F, mean_kernel(size), borderType=cv2.BORDER_REPLICATE)
    elif method == "Median":
        result = cv2.medianBlur(image, size)
    elif method == "Gaussian":
        result = cv2.filter2D(image, cv2.CV_32F, gaussian_kernel(size, sigma), borderType=cv2.BORDER_REPLICATE)
    elif method in ("Laplacian", "Sharpen"):
        laplacian = convolve_numpy(image, np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]], np.float32))
        result = laplacian if method == "Laplacian" else image.astype(np.float32) - amount * laplacian
    else:
        raise ValueError(f"Unknown spatial filter: {method}")
    return np.rint(np.clip(result, 0, 255)).astype(np.uint8)


def compare_convolution(image, kernel):
    image = np.asarray(image, dtype=np.float32)
    started = time.perf_counter()
    direct = convolve_numpy(image, kernel, "replicate")
    direct_seconds = time.perf_counter() - started
    started = time.perf_counter()
    # filter2D performs correlation; reverse the kernel to match convolution.
    opencv = cv2.filter2D(image, cv2.CV_32F, np.flip(np.asarray(kernel, np.float32), axis=(0, 1)),
                          borderType=cv2.BORDER_REPLICATE)
    opencv_seconds = time.perf_counter() - started
    difference = np.abs(direct - opencv)
    return direct, opencv, {"max_abs_difference": float(difference.max()),
                            "mean_abs_difference": float(difference.mean()),
                            "numpy_seconds": direct_seconds,
                            "opencv_seconds": opencv_seconds}
