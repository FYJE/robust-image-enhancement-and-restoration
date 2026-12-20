import unittest

import cv2
import numpy as np

from src.frequency_filters import apply_frequency, frequency_mask
from src.histogram import equalize_numpy, equalize_opencv
from src.intensity import contrast_stretch, gamma_transform
from src.metrics import psnr, ssim, synthetic_degradation
from src.spatial_filters import compare_convolution, convolve_numpy, gaussian_kernel


class AlgorithmTests(unittest.TestCase):
    def test_gamma_and_constant_contrast(self):
        image = np.array([[0, 64, 128, 255]], np.uint8)
        self.assertEqual(gamma_transform(image, 1.0).tolist(), image.tolist())
        self.assertEqual(contrast_stretch(np.full((2, 2), 30, np.uint8)).tolist(), [[0, 0], [0, 0]])

    def test_contrast_stretch_range(self):
        result = contrast_stretch(np.array([[20, 40, 60]], np.uint8))
        self.assertEqual(result.tolist(), [[0, 128, 255]])

    def test_equalization_mapping(self):
        image = np.array([[0, 0, 1, 2], [2, 3, 3, 3]], np.uint8)
        output, counts, normalized, cdf, mapping = equalize_numpy(image)
        self.assertEqual(int(counts.sum()), image.size)
        self.assertAlmostEqual(float(normalized.sum()), 1.0)
        self.assertEqual(output.shape, image.shape)
        self.assertTrue(np.all(np.diff(cdf) >= 0))
        self.assertEqual(equalize_numpy(np.full((2, 2), 7, np.uint8))[0].tolist(), [[7, 7], [7, 7]])
        self.assertLessEqual(np.abs(output.astype(int) - equalize_opencv(image).astype(int)).max(), 1)

    def test_direct_convolution_and_boundary(self):
        image = np.arange(25, dtype=np.uint8).reshape(5, 5)
        kernel = gaussian_kernel(3, 1)
        direct, opencv, comparison = compare_convolution(image, kernel)
        self.assertLess(comparison["max_abs_difference"], 1e-4)
        zero = convolve_numpy(np.ones((3, 3)), np.ones((3, 3)), border="zero")
        replicate = convolve_numpy(np.ones((3, 3)), np.ones((3, 3)), border="replicate")
        self.assertEqual(float(zero[0, 0]), 4.0)
        self.assertEqual(float(replicate[0, 0]), 9.0)

    def test_frequency_transfer_and_reconstruction(self):
        image = np.tile(np.arange(16, dtype=np.uint8), (16, 1))
        low = frequency_mask(image.shape, "Gaussian", "low", 4)
        high = frequency_mask(image.shape, "Gaussian", "high", 4)
        self.assertTrue(np.allclose(low + high, 1.0))
        output, parts = apply_frequency(image, "Gaussian", "low", 20)
        self.assertEqual(output.shape, image.shape)
        self.assertEqual(parts["mask"].shape, image.shape)
        self.assertLessEqual(float(np.abs(output.astype(float) - image).mean()), 1.0)

    def test_metrics_and_reproducibility(self):
        image = np.arange(64, dtype=np.uint8).reshape(8, 8)
        self.assertEqual(psnr(image, image), float("inf"))
        self.assertAlmostEqual(ssim(image, image), 1.0)
        first = synthetic_degradation(image, "gaussian_noise", seed=7, strength=0.05)
        second = synthetic_degradation(image, "gaussian_noise", seed=7, strength=0.05)
        self.assertTrue(np.array_equal(first, second))
        self.assertEqual(synthetic_degradation(image, "blur").shape, image.shape)
        self.assertEqual(synthetic_degradation(image, "uneven_illumination").shape, image.shape)
        self.assertEqual(synthetic_degradation(image, "salt_pepper").shape, image.shape)


if __name__ == "__main__":
    unittest.main()
