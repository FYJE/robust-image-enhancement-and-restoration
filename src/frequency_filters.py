"""Centered FFT filtering for grayscale images."""
import numpy as np


def frequency_mask(shape, family="Gaussian", pass_type="low", cutoff=30, order=2):
    if cutoff <= 0 or order < 1:
        raise ValueError("Cutoff and filter order must be positive.")
    rows, cols = shape
    y, x = np.ogrid[:rows, :cols]
    distance = np.sqrt((y - rows // 2) ** 2 + (x - cols // 2) ** 2)
    if family == "Ideal":
        low = (distance <= cutoff).astype(np.float32)
    elif family == "Butterworth":
        low = 1.0 / (1.0 + (distance / cutoff) ** (2 * order))
    elif family == "Gaussian":
        low = np.exp(-(distance ** 2) / (2 * cutoff ** 2))
    else:
        raise ValueError(f"Unknown frequency filter: {family}")
    return low.astype(np.float32) if pass_type == "low" else (1.0 - low).astype(np.float32)


def apply_frequency(image, family="Gaussian", pass_type="low", cutoff=30, order=2, sharpen=False):
    image = np.asarray(image, dtype=np.float32)
    spectrum = np.fft.fftshift(np.fft.fft2(image))
    mask = frequency_mask(image.shape, family, pass_type, cutoff, order)
    filtered_spectrum = spectrum * mask
    reconstructed = np.fft.ifft2(np.fft.ifftshift(filtered_spectrum)).real
    if sharpen and pass_type == "high":
        reconstructed = image + reconstructed
    output = np.rint(np.clip(reconstructed, 0, 255)).astype(np.uint8)
    magnitude = np.log1p(np.abs(spectrum))
    filtered_magnitude = np.log1p(np.abs(filtered_spectrum))
    return output, {"spectrum": magnitude, "mask": mask,
                    "filtered_spectrum": filtered_magnitude,
                    "raw_response": reconstructed}
