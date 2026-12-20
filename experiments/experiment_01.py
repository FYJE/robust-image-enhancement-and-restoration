"""Experiment 1: intensity transforms under low contrast and uneven lighting."""
import time
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

from src.histogram import equalize_numpy, equalize_opencv
from src.intensity import contrast_stretch, gamma_transform
from experiments.common import FIGURES, PAIRED_DATA, load_sources, load_degraded, measure, write_csv, ensure_outputs


def run():
    ensure_outputs()
    rows = []
    sample = None
    for meta, reference in load_sources():
        conditions = {"low_contrast": np.rint(55 + reference.astype(np.float32) * 0.55).clip(0, 255).astype(np.uint8),
                      "uneven_illumination": load_degraded(meta, "uneven_illumination")[1]}
        for condition, degraded in conditions.items():
            if degraded is None:
                raise FileNotFoundError(f"No {condition} example for {meta['image_id']}")
            if degraded.shape != reference.shape:
                degraded = cv2.resize(degraded, (reference.shape[1], reference.shape[0]),
                                      interpolation=cv2.INTER_AREA)
            outputs = []
            methods = [("gamma_0.5", lambda: gamma_transform(degraded, 0.5)),
                       ("gamma_1.0", lambda: gamma_transform(degraded, 1.0)),
                       ("gamma_1.8", lambda: gamma_transform(degraded, 1.8)),
                       ("contrast_stretch", lambda: contrast_stretch(degraded)),
                       ("equalize_numpy", lambda: equalize_numpy(degraded)[0]),
                       ("equalize_opencv", lambda: equalize_opencv(degraded))]
            eq_difference = np.abs(equalize_numpy(degraded)[0].astype(np.int16)
                                   - equalize_opencv(degraded).astype(np.int16))
            for method, operation in methods:
                started = time.perf_counter()
                output = operation()
                metrics = measure(reference, output, started)
                if method in ("equalize_numpy", "equalize_opencv"):
                    metrics["equalizer_mean_abs_difference"] = float(eq_difference.mean())
                    metrics["equalizer_max_abs_difference"] = int(eq_difference.max())
                else:
                    metrics["equalizer_mean_abs_difference"] = ""
                    metrics["equalizer_max_abs_difference"] = ""
                rows.append({"image_id": meta["image_id"], "condition": condition,
                             "method": method, **metrics})
                outputs.append((method, output))
            if sample is None:
                sample = (reference, conditions["low_contrast"], outputs)
    write_csv("experiment_01_intensity.csv", rows)
    reference, degraded, outputs = sample
    selected = [outputs[0], outputs[3], outputs[4]]
    fig, axes = plt.subplots(2, 3, figsize=(11, 7))
    axes[0, 0].imshow(reference, cmap="gray", vmin=0, vmax=255); axes[0, 0].set_title("Source scan")
    axes[0, 1].imshow(degraded, cmap="gray", vmin=0, vmax=255); axes[0, 1].set_title("Low contrast")
    for axis, (name, image) in zip(axes[0, 2:], selected[:1]):
        axis.imshow(image, cmap="gray", vmin=0, vmax=255); axis.set_title(name)
    for axis, (name, image) in zip(axes[1], selected[1:]):
        axis.imshow(image, cmap="gray", vmin=0, vmax=255); axis.set_title(name)
    for axis in axes.flat: axis.axis("off")
    fig.tight_layout()
    fig.savefig(FIGURES / "experiment_01_intensity.png", dpi=150)
    plt.close(fig)
    return len(rows)


if __name__ == "__main__":
    print(f"Rows: {run()}")
