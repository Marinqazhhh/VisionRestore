# VisionRestore · Image restoration under noise

**Undergraduate Innovation Training Program** · Project lead, algorithm design and implementation

If a restored image matches the low-resolution observation more closely, is it also closer to the original? This follow-up to my undergraduate project isolates that question using analytic test patterns.

![Changes in PSNR at two scales and three noise levels](results/noise.svg)

## A counterexample at 2× enlargement

For each input, start with bicubic interpolation and run four steps of iterative back-projection. Compare the output both to the low-resolution measurement and to the clean reference.

| Noise σ | Input error, before → after ↓ | Reference PSNR, before → after ↑ | Change |
| --- | ---: | ---: | ---: |
| 0 | 3.192 → 0.068 | 32.23 → 36.03 dB | +3.80 dB |
| 4 | 3.570 → 0.119 | 30.04 → 30.70 dB | +0.67 dB |
| 12 | 4.757 → 0.242 | 25.56 → 24.88 dB | −0.68 dB |

At σ = 12 the algorithm fits the noisy measurement more closely while losing fidelity to the clean target. The same reversal occurs at 4×. At σ = 4 and 2×, PSNR increases but tile SSIM decreases. A single metric can hide a trade-off.

[All 264 evaluations](results/runs.csv) · [Summary by condition](results/summary.csv) · [Original project and methods](PROJECT.md)

## Reproduce

Use Python 3.12 in a clean environment. No GPU, pretrained model, external dataset or camera access is required.

```bash
python -m pip install -r requirements.txt
python restore.py
python -m unittest -v
```

The [benchmark](restore.py) builds three grayscale test patterns, creates 66 matched low-resolution inputs and evaluates nearest-neighbor, bilinear, bicubic and iterative back-projection on each one. The script regenerates both CSV files and the SVG plot.

## How this relates to the original work

My undergraduate project investigated image restoration and super-resolution before recognition. The archived prototype includes a GFPGAN inference path. This public study focuses on the reconstruction step and uses new, non-personal test patterns. It reports no GFPGAN performance or recognition accuracy. See [the project record](PROJECT.md) for roles and evidence.
