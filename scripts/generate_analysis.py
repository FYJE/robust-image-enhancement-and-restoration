"""Save measured histogram, neighborhood and convolution analysis examples."""
import json

import cv2
import matplotlib.pyplot as plt
import numpy as np

from experiments.common import FIGURES, ROOT, load_sources, ensure_outputs
from src.histogram import equalize_numpy
from src.image_analysis import intensity_statistics, neighborhood_analysis
from src.spatial_filters import compare_convolution, gaussian_kernel


def run():
    ensure_outputs()
    meta, image = load_sources()[0]
    equalized, counts, normalized, cdf, mapping = equalize_numpy(image)
    binary = np.where(image >= np.median(image), 1, 0).astype(np.uint8)
    neighborhood = neighborhood_analysis(binary, permitted_values=(1,))
    tiny = np.array([[30, 40, 50], [60, 70, 80], [90, 100, 110]], np.float32)
    kernel = gaussian_kernel(3, 1.0)
    direct, opencv, timing = compare_convolution(tiny, kernel)
    details = {"image_id": meta["image_id"], "statistics": intensity_statistics(image),
               "histogram_counts": counts.tolist(), "normalized_histogram": normalized.tolist(),
               "equalized_cdf": cdf.tolist(), "equalization_mapping": mapping.tolist(),
               "neighborhood": neighborhood, "binary_threshold": float(np.median(image)),
               "convolution_example": {"input_neighborhood": tiny.tolist(), "kernel": kernel.tolist(),
                                       "numpy_output": direct.tolist(), "opencv_output": opencv.tolist(),
                                       "comparison": timing}}
    output_path = ROOT / "results" / "analysis"
    output_path.mkdir(parents=True, exist_ok=True)
    (output_path / "representative_analysis.json").write_text(json.dumps(details, indent=2), encoding="utf-8")
    fig, axes = plt.subplots(2, 2, figsize=(10, 7))
    axes[0, 0].imshow(image, cmap="gray", vmin=0, vmax=255); axes[0, 0].set_title("Original scan")
    axes[0, 1].plot(np.arange(256), counts); axes[0, 1].set_title("Original histogram")
    axes[1, 0].imshow(equalized, cmap="gray", vmin=0, vmax=255); axes[1, 0].set_title("Equalized scan")
    axes[1, 1].plot(np.arange(256), normalized, label="Original normalized")
    axes[1, 1].plot(np.arange(256), np.bincount(equalized.ravel(), minlength=256) / equalized.size,
                    label="Equalized normalized")
    axes[1, 1].set_title("Normalized histograms"); axes[1, 1].legend()
    for axis in axes.flat: axis.set_xlim(0, 255) if axis in (axes[0, 1], axes[1, 1]) else None
    fig.tight_layout(); fig.savefig(FIGURES / "representative_histogram.png", dpi=150); plt.close(fig)
    return details


if __name__ == "__main__":
    result = run()
    print(result["image_id"], result["statistics"], result["convolution_example"]["comparison"])
