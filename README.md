# A Comparative Study of Clustering Algorithms for Image Color Quantization

> Machine Learning course project, CADT (Fundamental Machine Learning, CSDS-G02 Team 05). Compares five palette-making methods (Median Cut, K-Means, GMM, BIRCH, DBSCAN) on the Kodak image set, or on any other folder of images.

---

## 1. About

### Motivation
A true-color image can use millions of colors. Color quantization replaces them with a small palette of K colors, so each pixel stores only a palette index. The image gets smaller, but some quality is lost. Choosing the palette is a clustering problem: group similar pixel colors and use each group's center as a palette color.

### Goals
- Build one pipeline where different palette methods can be swapped by name.
- Compare the methods on the same images, the same K (8, 16, 32, 64), the same color space and the same PNG encoder.
- Measure quality (MSE, PSNR, SSIM), file size (palette PNG bytes, compression ratio) and cost (time and memory of building the palette).
- Check if image complexity (or image category) changes which method is best.
- Rank the methods on all criteria together to see which one has the best balance.

### Methods compared

| Method | Library | Note |
|---|---|---|
| Median Cut | own code (NumPy) | Splits the color box with the widest range |
| K-Means | scikit-learn | Cluster centers become the palette |
| GMM | scikit-learn | Gaussian means become the palette |
| BIRCH | scikit-learn | Tree-based clustering, then merged to K |
| DBSCAN | scikit-learn | Has no K, so it needs extra handling (see section 5) |

### Status
In progress. The pipeline, the results tables, the plots and the analysis sections work. The Conclusion section of the notebook is still empty.

---

## 2. Repository Structure

```
Project/
├── dataset/
│   └── kodak/        # images (any other folder works too, see section 4)
├── results/
│   └── kodak/        # csv tables and plots, one folder per dataset
├── test/             # (fill in: what is in here)
├── main.ipynb        # full pipeline, experiments, analysis and plots
└── README.md
```

| Folder / file | What it does | How to use |
|---|---|---|
| `dataset/kodak/` | Input images (`kodim01.png` ... `kodim24.png`) | Download from Kaggle, put here |
| `main.ipynb` | Everything: load, quantize, score, analyse, plot | Run all cells from top to bottom |
| `results/<dataset>/` | `results_*.csv` (one row per image, method and K), summary tables and plots | Written by the notebook, named after the image folder |
| `test/` | (fill in) | (fill in) |

---

## 3. Installation

### Dataset
Kodak image set (24 uncompressed 24-bit PNG images):
https://www.kaggle.com/datasets/sherylmehta/kodak-dataset

Put the PNG files in `dataset/kodak/`. To use other images, see "Use your own images" in section 4.

### Dependencies
- Python 3
- numpy, pandas, matplotlib
- Pillow
- scikit-learn, scikit-image
- jupyter

```bash
pip install numpy pandas matplotlib pillow scikit-learn scikit-image jupyter
```

---

## 4. Usage

1. Open the notebook:
   ```bash
   jupyter notebook main.ipynb
   ```
2. Check the settings in the Setup cell (table below).
3. Run the cells in order. Do not skip the setup and function cells.

### Settings (Setup cell)

| Setting | Default | Meaning |
|---|---|---|
| `DATA_DIR` | `./dataset/kodak` | Folder with the images |
| `EXTENSIONS` | png, jpg, jpeg, bmp, tif, tiff, webp | Which files are used |
| `KS` | `[8, 16, 32, 64]` | Palette sizes (max 256) |
| `SAMPLE` | `10_000` | Pixels used to fit the palette, `None` = all pixels |
| `SEEDS` | `[0]` | Seeds for the sample and for K-Means / GMM, for example `[0, 1, 2]` to repeat |
| `SPACE` | `"rgb"` | `"rgb"` or `"lab"`, the space where colors are clustered |
| `MEASURE_MEMORY` | `True` | One extra clustering run per case to measure peak memory |
| `RERUN` | `False` | `True` = compute again even if a saved csv exists |

### Use your own images
1. Put the images in a folder, for example `dataset/mydata/`.
2. Set `DATA_DIR = "./dataset/mydata"` and run all cells.
3. Results are saved in `results/mydata/`, so the Kodak results are not overwritten.

Notes:
- Images in sub folders are found too. The sub folder name becomes the image category, for example `dataset/mydata/landscape/img1.png`. If there are 2 or more categories, section 9 of the notebook also shows the best method per category.
- Images do not need the same size. The complexity groups use edge strength, which depends on image size, so compare complexity only between images of similar size.
- Big images make the run slower (nearest color and SSIM scale with the number of pixels).
- A saved csv is reused only if the K list and the image list are the same. If you change the images or `KS`, it is computed again.

### Quantize one image
```python
old_img, new_img, idx, pal = quantize(
    "./dataset/kodak/kodim10.png",
    mode="kmeans",     # mediancut | kmeans | gmm | birch | dbscan
    n_colors=16,
    sample=10_000,     # fit the palette on 10,000 random pixels
)
mse, psnr, ssim = score(old_img, new_img)
show(new_img, "kmeans, K=16")
```

### Add a new method
```python
@get_palette.register("my_method")
def _(X, n_colors, seed=0):
    # X: (pixels, 3) array of colors in the clustering space (RGB or Lab)
    # return: (n_colors, 3) array of palette colors in the same space
    ...
```
After this, `mode="my_method"` works in `quantize` and is included in the full comparison automatically.

### Run the full comparison
The Experiment section loops over all images, seeds, K and methods, and stores one row per run in a DataFrame `df` (columns: `image, category, algorithm, K, seed, n_palette, n_used, top_share, bytes, orig_bytes, t_palette, peak_mb, mse, psnr, ssim`). It is saved as a csv, so the next run only loads it. The later sections print the tables and save the plots in `results/<dataset>/`.

---

## 5. How It Works

### Pipeline steps
1. **Load pixels.** Read the image as RGB and reshape from `(h, w, 3)` to `(pixels, 3)`. If `SPACE = "lab"`, convert the colors to Lab.
2. **Make the palette.** Run the chosen method on a random sample of the pixels to get K colors.
3. **Replace colors.** For each pixel, find the nearest palette color (Euclidean distance, in chunks to keep memory low) and store its index.
4. **Encode.** Convert the palette to RGB and save the indices and the palette as a palette-mode PNG (`to_png`). The byte size of this file is the size measure.
5. **Decode and score.** Read the PNG back and compare it with the original using MSE, PSNR and SSIM.
6. **Measure cost.** Time and peak memory are measured around the palette-building step only, not around loading or nearest color.

### Why these settings
- **`sample=10_000`**: the palette is fitted on a random subset of pixels, because clustering all pixels of every image is slow. Every pixel is still replaced at step 3.
- **DBSCAN**: it has no K. The code tries a large `eps` first and shrinks it until there are at least K clusters. The cluster centers and the noise points are then merged to exactly K colors with weighted K-Means. If everything is noise, it falls back to K-Means.
- **GMM** uses `covariance_type="diag"` and `reg_covar=1.0` to keep the covariance estimates stable.
- **BIRCH** uses `threshold=8.0`, then merges its clusters down to K.
- **Seeds are fixed** (`SEEDS = [0]`) so runs can be repeated. Median Cut and BIRCH do not use the seed.
- **Time and memory are measured in two separate runs**, because `tracemalloc` slows the code down.
- **Palette colors are rounded** to the nearest integer before encoding, so the scored image is exactly what the PNG stores.

### Metrics
| Metric | Meaning | Better |
|---|---|---|
| MSE | Average squared pixel error (in RGB) | Lower |
| PSNR (dB) | Log scale of MSE | Higher |
| SSIM | Similarity of luminance, contrast and structure (1.0 = identical) | Higher |
| Bytes | Size of the palette PNG | Lower |
| Size (% of original) | Palette PNG bytes / original image saved as PNG with the same settings | Lower |
| Compression ratio | Original PNG bytes / palette PNG bytes | Higher |
| Time (s) | Wall time of the palette-building step | Lower |
| Peak memory (MB) | `tracemalloc` peak inside the palette-building step | Lower |
| `n_used` | How many palette colors are really used in the image | Equals K when healthy |
| `top_share` | Pixel share of the most used palette color | Lower = more even palette |

### How the numbers are summarized
Each value is first averaged over seeds per image, then summarized over the images. The notebook prints `mean ± std`, where the std is across images (how much the result depends on the picture). Compression ratio uses the median, because a few images with a huge ratio would pull the mean.

---

## 6. Results

Kodak set, 24 images, RGB, one seed (0), sample = 10,000 pixels.

### PSNR (dB), higher is better

| Method | K=8 | K=16 | K=32 | K=64 |
|---|---|---|---|---|
| K-Means | 26.89 | 30.17 | 33.15 | 35.75 |
| GMM | 26.54 | 29.73 | 32.77 | 35.42 |
| BIRCH | 25.33 | 28.36 | 31.04 | 33.63 |
| Median Cut | 24.90 | 27.49 | 30.42 | 33.11 |
| DBSCAN | 21.26 | 25.77 | 29.60 | 33.29 |

### SSIM, higher is better

| Method | K=8 | K=16 | K=32 | K=64 |
|---|---|---|---|---|
| GMM | 0.827 | 0.884 | 0.925 | 0.952 |
| K-Means | 0.827 | 0.881 | 0.922 | 0.951 |
| Median Cut | 0.798 | 0.845 | 0.886 | 0.918 |
| BIRCH | 0.784 | 0.841 | 0.880 | 0.914 |
| DBSCAN | 0.691 | 0.792 | 0.857 | 0.909 |

### Images won (best of 24) at each K

| Method | PSNR K=8 / 16 / 32 / 64 | SSIM K=8 / 16 / 32 / 64 |
|---|---|---|
| K-Means | 24 / 24 / 24 / 21 | 8 / 8 / 3 / 5 |
| GMM | 0 / 0 / 0 / 0 | 12 / 15 / 21 / 18 |
| Median Cut | 0 / 0 / 0 / 0 | 2 / 1 / 0 / 0 |
| BIRCH | 0 / 0 / 0 / 0 | 2 / 0 / 0 / 0 |
| DBSCAN | 0 / 0 / 0 / 3 | 0 / 0 / 0 / 1 |

### File size (% of original PNG), lower is smaller

| Method | K=8 | K=16 | K=32 | K=64 |
|---|---|---|---|---|
| DBSCAN | 7.44 | 10.96 | 13.40 | 19.32 |
| BIRCH | 8.25 | 11.06 | 12.32 | 16.28 |
| K-Means | 9.96 | 13.41 | 16.12 | 21.60 |
| GMM | 10.33 | 14.03 | 16.51 | 21.70 |
| Median Cut | 10.38 | 13.35 | 15.18 | 19.48 |

### Cost of building the palette

| Method | Time (s) K=8 → K=64 | Peak memory (MB) K=8 → K=64 |
|---|---|---|
| Median Cut | 0.005 → 0.033 | 0.54 → 0.55 |
| K-Means | 0.028 → 0.075 | 1.12 → 1.43 |
| BIRCH | 0.107 → 0.108 | 0.55 → 0.54 |
| GMM | 0.057 → 0.434 | 3.98 → 30.15 |
| DBSCAN | 0.498 → 0.682 | 2.73 → 2.73 |

### Pixel share of the most used color

| Method | K=8 | K=16 | K=32 | K=64 |
|---|---|---|---|---|
| K-Means | 0.256 | 0.159 | 0.093 | 0.055 |
| GMM | 0.247 | 0.142 | 0.093 | 0.058 |
| Median Cut | 0.261 | 0.198 | 0.146 | 0.103 |
| BIRCH | 0.378 | 0.266 | 0.197 | 0.140 |
| DBSCAN | 0.519 | 0.331 | 0.224 | 0.130 |

### Overall balance (average rank over PSNR, SSIM, bytes, time, memory; 1 = best)

| Method | K=8 | K=16 | K=32 | K=64 |
|---|---|---|---|---|
| K-Means | 2.2 | 2.4 | 2.4 | 2.4 |
| Median Cut | 2.6 | 2.4 | 2.6 | 2.8 |
| BIRCH | 3.0 | 2.8 | 2.4 | 2.4 |
| GMM | 3.2 | 3.4 | 3.4 | 3.4 |
| DBSCAN | 4.0 | 4.0 | 4.2 | 4.0 |

All 5 criteria have the same weight, so this ranking changes if you care more about quality than about time and memory.

![image](/graphs/kodim01_metrics_vs_K.png)

### Summary
- **Quality:** K-Means has the best PSNR at every K. GMM is within 0.45 dB of it and has the best SSIM from K=16. Quality rises for all methods as K grows.
- **File size:** DBSCAN and BIRCH make the smallest files, but their most used color covers many more pixels than in K-Means (DBSCAN 52% at K=8, K-Means 26%). A smaller file here comes with a more uneven palette and lower quality, so it is not a better compression.
- **Cost:** Median Cut is the fastest. K-Means stays cheap as K grows. GMM time and memory grow with K (30 MB at K=64). BIRCH time does not change with K. DBSCAN is the slowest.
- **Image complexity:** K-Means has the best PSNR in the low, mid and high complexity groups at every K. The best SSIM is GMM, except K-Means at K=8 for mid and high. In this data the complexity groups do not change the ranking.
- **Balance:** K-Means has the best or tied-best average rank at every K. BIRCH ties with it at K=32 and K=64. DBSCAN is last at every K, although its PSNR gap to the others gets smaller as K grows.

---

## 7. Known Limitations

- Only 24 photos from one dataset. There are no illustrations or smooth gradients, and the complexity groups use edge strength, not labelled categories like landscape or portrait.
- One seed and one sample size. The results can change a little with other seeds or another `SAMPLE`.
- Hyperparameters are fixed: DBSCAN `eps` schedule, BIRCH `threshold=8.0`, GMM `reg_covar=1.0`. Other values could change the ranking, especially for DBSCAN and BIRCH.
- Memory is measured with `tracemalloc`, which only sees Python and NumPy memory, not memory allocated inside C code. Time is wall time on one machine.
- Quality metrics are computed in RGB, also when `SPACE = "lab"`, which favors clustering done in RGB.
- PNG size depends on how regular the index map is, not only on K, so a smaller file does not mean a better method.
- Median Cut used fewer than K colors in 2 images at K=32 and 2 images at K=64 (mean `n_used` 31.9 and 63.9). The sanity check in section 8 of the notebook lists which images.
- The overall balance ranking gives the same weight to all 5 criteria.

---

## 8. Related Links

**Dataset**
- Kodak dataset on Kaggle: https://www.kaggle.com/datasets/sherylmehta/kodak-dataset

**Clustering**
- scikit-learn clustering guide: https://scikit-learn.org/stable/modules/clustering.html
- scikit-learn Gaussian mixture guide: https://scikit-learn.org/stable/modules/mixture.html

**Metrics**
- scikit-image metrics (SSIM): https://scikit-image.org/docs/stable/api/skimage.metrics.html

---

## 9. Author

Monotai, Data Science and Machine Learning, Cambodia Academy of Digital Technology (CADT)

## 10. License

(add a license here, for example MIT)
