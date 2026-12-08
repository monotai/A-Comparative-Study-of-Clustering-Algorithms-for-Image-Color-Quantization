# A Comparative Study of Clustering Algorithms for Image Color Quantization

> Machine Learning course project, CADT. Compares five palette-making methods (Median Cut, K-Means, GMM, BIRCH, DBSCAN) on the Kodak image set.

---

## 1. About

### Motivation
A true-color image can use millions of colors. Color quantization replaces them with a small palette of K colors, so each pixel stores only a palette index. The image gets smaller, but some quality is lost. Choosing the palette is a clustering problem: group similar pixel colors and use each group's center as a palette color.

### Goals
- Build one pipeline where different palette methods can be swapped by name.
- Compare the methods on the same images and the same K (2, 4, 8, 16).
- Measure quality (MSE, PSNR, SSIM) and file size (palette PNG bytes).

### Methods compared

| Method | Library | Note |
|---|---|---|
| Median Cut | own code (NumPy) | Splits the color box with the widest range |
| K-Means | scikit-learn | Cluster centers become the palette |
| GMM | scikit-learn | Gaussian means become the palette |
| BIRCH | scikit-learn | Tree-based clustering, then merged to K |
| DBSCAN | scikit-learn | Has no K, so it needs extra handling (see section 5) |

![image](./graphs/kodim01_k8_vs_orig.png)

### Status
In progress. The pipeline and the results tables work. The Conclusion section of the notebook is still empty.

---

## 2. Repository Structure

```
Project/
├── dataset/     # Kodak images (dataset/kodak/*.png)
├── graphs/      # comparison plots saved by the notebook
├── results/     # (fill in: what is saved here)
├── test/        # (fill in: what is in here)
├── main.ipynb   # full pipeline, experiments and plots
└── README.md
```

| Folder / file | What it does | How to use |
|---|---|---|
| `dataset/kodak/` | Input images (`kodim01.png` ... `kodim24.png`) | Download from Kaggle, put here |
| `main.ipynb` | Everything: load, quantize, score, plot | Run all cells from top to bottom |
| `graphs/` | Bar charts of size, MSE, PSNR, SSIM per K | Written by the plot function |
| `results/` | (fill in) | (fill in) |
| `test/` | (fill in) | (fill in) |

---

## 3. Installation

### Dataset
Kodak image set (24 uncompressed 24-bit PNG images):
https://www.kaggle.com/datasets/sherylmehta/kodak-dataset

Put the PNG files in `dataset/kodak/`.

### Dependencies
- Python 3
- numpy, pandas, matplotlib, seaborn
- Pillow
- scikit-learn, scikit-image
- jupyter

```bash
pip install numpy pandas matplotlib seaborn pillow scikit-learn scikit-image jupyter
```

---

## 4. Usage

1. Open the notebook:
   ```bash
   jupyter notebook main.ipynb
   ```
2. Run the cells in order. Do not skip the setup and function cells.

### Quantize one image
```python
old_img, new_img, idx, pal = quantize(
    "./dataset/kodak/kodim10.png",
    mode="kmeans",     # mediancut | kmeans | gmm | birch | dbscan
    n_colors=8,
    sample=10_000,     # fit the palette on 10,000 random pixels
)
mse, psnr, ssim = score(old_img, new_img)
show(new_img, "kmeans, K=8")
```

### Add a new method
```python
@get_palette.register("my_method")
def _(X, n_colors):
    # X: (pixels, 3) array of RGB values
    # return: (n_colors, 3) array of palette colors
    ...
```
After this, `mode="my_method"` works in `quantize` and is included in the full comparison automatically.

### Run the full comparison
The Result section loops over all images, K in [2, 4, 8, 16] and all methods, then stores one row per run in a DataFrame `df` (columns: `image, algorithm, K, bytes, mse, psnr, ssim`). The plot function saves figures to `graphs/`.

---

## 5. How It Works

### Pipeline steps
1. **Load pixels.** Read the image and reshape from `(h, w, 3)` to `(pixels, 3)`.
2. **Make the palette.** Run the chosen method on the pixels (or on a random sample) to get K colors.
3. **Replace colors.** For each pixel, find the nearest palette color (Euclidean distance) and store its index.
4. **Encode.** Save the indices and the palette as a palette-mode PNG (`to_png`). The byte size of this file is the size measure.
5. **Decode and score.** Read the PNG back and compare it with the original using MSE, PSNR and SSIM.

### Why these settings
- **`sample=10_000`**: the palette is fitted on a random subset of pixels, because clustering all pixels of every image is slow. Every pixel is still replaced at step 3.
- **DBSCAN**: it has no K. The code tries a large `eps` first and shrinks it until there are at least K clusters. The cluster centers and the noise points are then merged to exactly K colors with weighted K-Means. If everything is noise, it falls back to K-Means.
- **GMM** uses `covariance_type="diag"` and `reg_covar=1.0` to keep the covariance estimates stable.
- **BIRCH** uses `threshold=8.0`, then merges its clusters down to K.
- **Seeds are fixed** (`random_state=0`) so runs can be repeated.

### Metrics
| Metric | Meaning | Better |
|---|---|---|
| MSE | Average squared pixel error | Lower |
| PSNR (dB) | Log scale of MSE | Higher |
| SSIM | Similarity of luminance, contrast and structure (1.0 = identical) | Higher |
| Bytes | Size of the palette PNG | Lower |

---

## 6. Results

### Quick test (`kodim10.png`, K = 4)

| Method | MSE | PSNR | SSIM |
|---|---|---|---|
| Median Cut | 381.4 | 22.32 | 0.710 |
| K-Means | 259.2 | 23.99 | 0.732 |
| GMM | 259.8 | 23.98 | 0.735 |
| BIRCH | 436.1 | 21.73 | 0.671 |
| DBSCAN | 642.2 | 20.05 | 0.682 |

### PSNR (dB) by K, averaged over all images

| Method | K=2 | K=4 | K=8 | K=16 |
|---|---|---|---|---|
| K-Means | 19.15 | 23.27 | 26.88 | 30.16 |
| GMM | 18.96 | 22.97 | 26.52 | 29.71 |
| BIRCH | 18.49 | 22.05 | 25.34 | 28.37 |
| Median Cut | 18.42 | 21.55 | 24.90 | 27.50 |
| DBSCAN | 15.58 | 18.51 | 21.24 | 25.76 |

### Mean rank (1 = best)

| Method | PSNR | SSIM | Bytes | Mean rank |
|---|---|---|---|---|
| K-Means | 1 | 2 | 3 | 2.00 |
| GMM | 2 | 1 | 4 | 2.33 |
| BIRCH | 3 | 4 | 2 | 3.00 |
| DBSCAN | 5 | 5 | 1 | 3.67 |
| Median Cut | 4 | 3 | 5 | 4.00 |

**Summary:** K-Means and GMM give the best quality at every K and are very close to each other. DBSCAN makes the smallest files but has the worst quality. Quality rises for all methods as K grows.

Plots are in `graphs/`.

---

## 7. Known Limitations

- The "Size (% of Original)" plot uses the largest palette PNG of each image as the reference, not the real original file size. Read it as a comparison between methods, not as a true compression ratio.
- The plot files are named `kodim01_k*_vs_orig.png`, but the values are averaged over all images in `df`.
- The palette is fitted on a 10,000-pixel sample, so results can change a little with a different sample size.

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