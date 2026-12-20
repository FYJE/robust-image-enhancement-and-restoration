"""Small processing pipeline used by the GUI and experiments."""
from .histogram import equalize_numpy
from .intensity import contrast_stretch, gamma_transform
from .spatial_filters import apply_spatial
from .frequency_filters import apply_frequency


def process(image, algorithm, gamma=0.7, kernel_size=3, sigma=1.0,
            cutoff=30, filter_family="Gaussian", filter_order=2, amount=1.0):
    if algorithm == "Gamma":
        return gamma_transform(image, gamma), {}
    if algorithm == "Contrast stretch":
        return contrast_stretch(image), {}
    if algorithm == "Histogram equalization":
        output, *_ = equalize_numpy(image)
        return output, {}
    if algorithm in ("Mean", "Median", "Gaussian", "Laplacian", "Sharpen"):
        return apply_spatial(image, algorithm, kernel_size, sigma, amount), {}
    if algorithm in ("Frequency low-pass", "Frequency high-pass", "Frequency high-pass sharpen"):
        pass_type = "low" if algorithm == "Frequency low-pass" else "high"
        return apply_frequency(image, filter_family, pass_type, cutoff, filter_order,
                               sharpen=algorithm.endswith("sharpen"))
    raise ValueError(f"Unknown algorithm: {algorithm}")
