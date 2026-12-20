# Practical defense guide

## Start with an unseen image

Run `main.py`, load an image that is not in the experiment folders, and note its dimensions and intensity range. The app converts to grayscale. Choose one algorithm, predict its effect, change one parameter, process again, and explain the difference using the before/after view and histogram. The centered log spectrum shows low frequencies near the center and high frequencies farther away.

## Important equations

Gamma transform: `s = 255 (r/255)^gamma`. Gamma below 1 brightens midtones; gamma above 1 darkens them. At gamma 1, pixels remain unchanged.

Contrast stretching maps the source minimum to 0 and maximum to 255. For a constant image, the implementation returns zeros so it avoids division by zero.

Histogram equalization forms counts `h[i]`, probabilities `p[i] = h[i]/N`, cumulative sum `CDF[i]`, and a lookup table. Each source gray level indexes this table. OpenCV and the NumPy implementation may differ by integer rounding or CDF conventions; report measured differences.

Mean filtering averages a local window; median filtering selects its middle sorted sample and resists isolated salt/pepper impulses. Gaussian filtering uses weights that decrease with distance from the center. Larger windows suppress more noise but can blur thin strokes. Laplacian filtering uses a second spatial difference. A sharpened image is `source - amount * Laplacian` for the sign convention used here.

The scratch convolution explicitly pads with replicated borders, places a reversed kernel over the neighborhood, multiplies corresponding values and sums. Reversing both axes makes it convolution; OpenCV `filter2D` is correlation, so the comparison reverses the kernel before calling OpenCV. Symmetric Gaussian and Laplacian kernels are equal under reversal.

FFT filtering computes `fftshift(fft2(image))`, multiplies once by a centered transfer mask, then applies `ifft2(ifftshift(...))`. Ideal masks have abrupt transitions and may create ringing; Butterworth and Gaussian masks transition more smoothly. Low-pass filtering smooths but removes detail. High-pass filtering emphasizes edges and its raw signed response is distinct from adding that response to produce a sharpened image.

## Manual neighborhood trace

For the 3x3 patch below, a 3x3 mean kernel has nine weights of `1/9`. The output at the center is `(30+40+50+60+70+80+90+100+110)/9 = 70`. The code uses replicated boundary pixels for the general operation; this center example has no boundary contribution.

```text
30  40  50
60  70  80
90 100 110
```

`N4` contains north, south, east and west. `ND` contains the four diagonal pixels. `N8 = N4 union ND`. Adjacency further requires that both pixels belong to the explicitly selected set `V`; the analysis JSON demonstrates 4- and 8-adjacency on a binary region extracted from the representative scan.

## Manual equalization trace

Use `results/analysis/representative_analysis.json`. The `histogram_counts` array gives `h[i]`, `normalized_histogram` gives `p[i]`, `equalized_cdf` gives the accumulated probability, and `equalization_mapping` gives the output intensity for each input level. To trace a pixel, look up its gray value in the mapping array.

## Controlled experiment interpretation

Experiment 1 compares gamma below, at, and above one, contrast stretch, and both equalizers on low contrast and uneven lighting. Equalization may over-expand background texture or noise. Experiment 2 measures MSE, PSNR, SSIM and edge MSE for 3x3, 5x5 and 7x7 mean, median and Gaussian filters under two noise types. Experiment 3 varies frequency family and cutoff and includes the spectrum, mask and filtered spectrum. Experiment 4 chooses among three processing orders using only development SSIM. Experiment 5 evaluates the frozen choice on 10 held-out source identities.

All paired scores compare outputs to the original FUNSD scan from which controlled degradations were made. The scan is a useful paired reference, but not guaranteed defect-free ground truth. For genuinely degraded scans with no clean counterpart, PSNR and SSIM are not appropriate; visual criteria and documented failure cases must be used.
