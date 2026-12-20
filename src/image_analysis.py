"""Image intensity and neighborhood analysis."""
import numpy as np
from .histogram import histogram


def intensity_statistics(image):
    values = np.asarray(image, dtype=np.uint8)
    return {"minimum": int(values.min()), "maximum": int(values.max()),
            "range": int(values.max()) - int(values.min()),
            "mean": float(values.mean()), "variance": float(values.var())}


def neighborhood_analysis(image, row=None, col=None, permitted_values=(0, 1)):
    values = np.asarray(image, dtype=np.uint8)
    row = values.shape[0] // 2 if row is None else row
    col = values.shape[1] // 2 if col is None else col
    if row <= 0 or col <= 0 or row >= values.shape[0] - 1 or col >= values.shape[1] - 1:
        raise ValueError("Selected pixel must have a complete 3x3 neighborhood.")
    region = values[row - 1:row + 2, col - 1:col + 2]
    center = (row, col)
    n4 = [(row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)]
    nd = [(row - 1, col - 1), (row - 1, col + 1), (row + 1, col - 1), (row + 1, col + 1)]
    n8 = n4 + nd
    allowed = set(permitted_values)
    center_in_v = int(values[center]) in allowed
    adjacent = lambda points: [point for point in points
                               if center_in_v and int(values[point]) in allowed]
    return {"row": row, "col": col, "region": region.tolist(), "N4": [values[p].item() for p in n4],
            "ND": [values[p].item() for p in nd], "N8": [values[p].item() for p in n8],
            "V": sorted(allowed), "4_adjacency": adjacent(n4), "8_adjacency": adjacent(n8)}


def analyze(image):
    counts, normalized = histogram(image)
    return {"statistics": intensity_statistics(image), "histogram_counts": counts,
            "normalized_histogram": normalized}
