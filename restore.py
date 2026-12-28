"""Synthetic grayscale restoration benchmark. No camera data or downloads."""
from pathlib import Path
import csv
import numpy as np
from PIL import Image

OUT = Path(__file__).parent / "results"
METHODS = ("nearest", "bilinear", "bicubic", "backprojection")
LEVELS = (0, 4, 12)
SCALES = (2, 4)
SEEDS = (7, 17, 27, 37, 47)


def charts(n=192):
    """Three analytic targets in the intensity range 0..255."""
    y, x = np.mgrid[:n, :n] / n
    edge = 36 + 184 * (x > .29 + .48*y)
    rings = 128 + 95*np.cos(230*((x-.5)**2 + (y-.5)**2))
    texture = 118 + 56*np.sin(10*np.pi*x) + 32*np.sin(30*np.pi*(x+y)) + 15*np.cos(28*np.pi*y)
    return dict(edge=edge, rings=rings, texture=texture)


def reduce(a, scale):
    h, w = a.shape
    if scale < 1 or h % scale or w % scale:
        raise ValueError("Image dimensions must be divisible by the scale")
    return a.reshape(h//scale, scale, w//scale, scale).mean((1, 3))


def expand(a, scale, kernel):
    h, w = a.shape
    img = Image.fromarray(a.astype("float32"))
    return np.asarray(img.resize((w*scale, h*scale), Image.Resampling[kernel.upper()]),
                      dtype=float)


def restore(low, scale, method, iterations=4):
    if method not in METHODS:
        raise ValueError(method)
    base = "bicubic" if method == "backprojection" else method
    estimate = np.clip(expand(low, scale, base), 0, 255)
    if method == "backprojection":
        for _ in range(iterations):
            residual = low - reduce(estimate, scale)
            estimate = np.clip(estimate + .8*expand(residual, scale, "bicubic"), 0, 255)
    return estimate


def psnr(a, b):
    mse = np.mean((a-b)**2)
    return np.inf if mse == 0 else 10*np.log10(255**2/mse)


def tile_ssim(a, b):
    """Mean over disjoint 8x8 tiles using population moments and range 255."""
    def tiles(x):
        h, w = x.shape
        return x.reshape(h//8, 8, w//8, 8).transpose(0, 2, 1, 3).reshape(-1, 64)
    x, y = tiles(a), tiles(b)
    u, v = x.mean(1), y.mean(1)
    cov = ((x-u[:, None]) * (y-v[:, None])).mean(1)
    c1, c2 = (.01*255)**2, (.03*255)**2
    return np.mean((2*u*v+c1)*(2*cov+c2) /
                   ((u*u+v*v+c1)*(x.var(1)+y.var(1)+c2)))


def sweep():
    for idx, (name, ref) in enumerate(charts().items()):
        for scale in SCALES:
            clean = reduce(ref, scale)
            for sigma in LEVELS:
                for seed in SEEDS if sigma else (0,):
                    rng = np.random.default_rng([seed, idx, scale])
                    low = np.clip(clean + rng.normal(0, sigma, clean.shape), 0, 255)
                    for method in METHODS:
                        img = restore(low, scale, method)
                        error = np.mean(np.abs(reduce(img, scale)-low))
                        yield (name, scale, sigma, seed, method, psnr(ref, img),
                               tile_ssim(ref, img), error)


def means(rows):
    for scale in SCALES:
        for sigma in LEVELS:
            for method in METHODS:
                subset = [r[5:] for r in rows if (r[1], r[2], r[4]) == (scale, sigma, method)]
                yield (scale, sigma, method, len(subset), *np.mean(subset, axis=0))


def main():
    OUT.mkdir(exist_ok=True)
    records = list(sweep())
    summary = list(means(records))
    for file, header, rows in [("runs", "chart scale sigma seed method", records),
                               ("summary", "scale sigma method n", summary)]:
        with (OUT / (file + ".csv")).open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow((header + " psnr_db tile_ssim consistency_mae").split())
            for row in rows:
                writer.writerow([*row[:-3], *(f"{v:.6f}" for v in row[-3:])])
    from figure import plot
    (OUT / "noise.svg").write_text(plot(summary), encoding="utf-8")


if __name__ == "__main__":
    main()
