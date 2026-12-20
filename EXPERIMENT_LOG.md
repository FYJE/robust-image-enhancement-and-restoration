# Experiment log

Generated from the measured experiment CSV files.

| Experiment | Command | Status and measured output |
|---|---|---|
| 1. Intensity transforms | `python -m experiments.experiment_01` | COMPLETED: 240 rows; 240 cases |
| 2. Spatial filters | `python -m experiments.experiment_02` | COMPLETED: 360 rows; 360 cases |
| 3. Spatial vs frequency | `python -m experiments.experiment_03` | COMPLETED: 200 rows; 200 cases |
| 4. Processing order | `python -m experiments.experiment_04` | COMPLETED: 120 rows; 120 cases |
| 5. Held-out evaluation | `python -m experiments.experiment_05` | COMPLETED: 40 rows; 40 paired outputs; 10 test sources |

Paired source: NIST SD6 (SFRS2), 30 original pages from 30 submissions.
Fixed split: 20 development, 10 held-out test; seed 2026. FUNSD: 199 real degraded scans, qualitative review only.
Controlled set: 120 variants (30 each for Gaussian noise, salt-and-pepper noise, uneven illumination and blur); seed 2026.
Frozen pipeline: `gamma_then_gaussian`. Chosen by highest mean development SSIM before held-out evaluation.
Held-out means against the original clean source: PSNR 15.2945 dB, SSIM 0.69873; PSNR fell versus degraded input in 30/40 cases and SSIM in 40/40.
All timings are algorithm-call wall times, captured before MSE/PSNR/SSIM calculation. No full-reference metrics are calculated for native FUNSD scans.
