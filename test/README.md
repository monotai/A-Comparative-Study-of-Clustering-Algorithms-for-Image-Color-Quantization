# A Comparative Study of Clustering Algorithms for Image Color Quantization

A comparative study of five color quantization approaches, evaluating image reconstruction quality, actual encoded file size, and computational efficiency.

## 1. Project Overview

Digital images can contain thousands or millions of distinct colors. Color quantization reduces the number of colors by representing similar colors with a smaller set of representative colors.

This project investigates how different clustering and color quantization algorithms perform when reducing an image to a limited color palette.

The study compares five approaches:

1. K-Means
2. Gaussian Mixture Model (GMM)
3. DBSCAN
4. Median Cut
5. BIRCH

Each method will be evaluated using the same input images, color space, palette sizes, and output encoding conditions.

## 2. Research Objectives

- Implement five color quantization approaches in a shared processing pipeline.
- Compare reconstruction quality at different palette sizes.
- Measure actual encoded image file sizes and compression ratios.
- Compare runtime and memory consumption.
- Investigate how image content affects algorithm performance.
- Identify which approaches provide the best balance between quality, storage, and computational efficiency.

## 3. Research Questions

| ID | Research question |
|---|---|
| Q1 | Which algorithm preserves the best visual quality at a fixed palette size? |
| Q2 | Which approach produces the smallest actual encoded file? |
| Q3 | How do runtime and memory consumption differ? |
| Q4 | Does image complexity change the relative performance? |
| Q5 | Which method offers the strongest overall balance? |

## 4. Datasets

The project will use three existing public image datasets.

| Dataset | Planned role |
|---|---|
| Kodak PhotoCD | Image quality benchmark |
| DIV2K | Diverse high-resolution images |
| USC-SIPI Image Database | Supplementary image content, including textures and other image types |

### Dataset handling

- Use the original image dimensions initially.
- Use RGB as the initial color representation.
- Support common image formats, including PNG, JPEG, and TIFF.
- Inspect images before running experiments.
- Record image dimensions, channels, format, and original file size.
- Identify corrupted files, duplicates, grayscale images, and images with transparency.
- Record dataset sources and usage conditions.

Dataset-specific selection and filtering criteria will be documented after inspection.

## 5. Experimental Configuration

### 5.1 Global configuration

| Parameter | Initial setting |
|---|---|
| Color space | RGB |
| Image resizing | Disabled |
| Palette sizes (K) | 8, 16, 32, 64 |
| Output format | Indexed PNG |
| Random seed | 42 |
| Repeated runs | 3 for stochastic algorithms |

The random seed and number of runs will be applied where appropriate. Deterministic algorithms do not require repeated stochastic runs.

### 5.2 Algorithm-specific configuration

| Algorithm | Main parameters |
|---|---|
| K-Means | Number of clusters, maximum iterations, random seed |
| GMM | Number of components, covariance type, maximum iterations |
| DBSCAN | Epsilon (`eps`), minimum samples (`min_samples`) |
| Median Cut | Maximum number of palette colors |
| BIRCH | Number of clusters, threshold, branching factor |

DBSCAN does not naturally produce an exact number of K clusters. Its adaptation to the required palette size must therefore be defined and documented separately.

## 6. Common Processing Pipeline

Every algorithm will follow the same general processing pipeline.

1. **Input image:** Load an image from a selected dataset.
2. **Pixel extraction:** Convert the image into a collection of pixel values.
3. **Color representation:** Represent each pixel as an RGB vector.
4. **Quantization algorithm:** Apply the selected algorithm to group similar colors.
5. **Palette generation:** Obtain representative colors from the algorithm.
6. **Pixel replacement:** Map each original pixel to a representative palette color.
7. **Image encoding:** Save the reconstructed image as an indexed PNG.
8. **Evaluation:** Calculate image quality, file size, runtime, and memory metrics.

### Pixel representation

An RGB image with dimensions $(H \times W)$ is represented as:

$
I \in \mathbb{R}^{H \times W \times 3}
$

For clustering, the image is reshaped into a pixel matrix:

$
X \in \mathbb{R}^{N \times 3}
$

where:

$
N = H \times W
$

Each row represents one pixel with three features: red, green, and blue.

## 7. Evaluation Metrics

### 7.1 Image quality

| Metric | Purpose |
|---|---|
| MSE | Measures average squared pixel difference |
| PSNR | Measures reconstruction error on a logarithmic scale |
| SSIM | Measures structural similarity between images |

### 7.2 Storage and compression

| Metric | Purpose |
|---|---|
| Original file size | Size of the input image |
| Quantized file size | Actual size of the encoded indexed PNG |
| Compression ratio | Original file size divided by quantized file size |

### 7.3 Computational efficiency

| Metric | Purpose |
|---|---|
| Runtime | Time required to perform quantization |
| Peak memory | Maximum memory consumed during processing |

A smaller output file does not automatically indicate better reconstruction quality. All evaluation dimensions must be considered together.

## 8. Planned Project Structure

```text
image-color-quantization/
│
├── datasets/
│   ├── kodak/
│   ├── div2k/
│   └── usc-sipi/
│
├── configs/
│   └── config.yaml
│
├── src/
│   ├── data/
│   │   ├── loader.py
│   │   └── preprocessing.py
│   │
│   ├── algorithms/
│   │   ├── kmeans.py
│   │   ├── gmm.py
│   │   ├── dbscan.py
│   │   ├── median_cut.py
│   │   └── birch.py
│   │
│   ├── quantization/
│   │   ├── palette.py
│   │   └── reconstruction.py
│   │
│   ├── evaluation/
│   │   ├── quality.py
│   │   ├── compression.py
│   │   └── performance.py
│   │
│   └── pipeline.py
│
├── outputs/
│   ├── images/
│   ├── results/
│   └── logs/
│
├── main.py
├── requirements.txt
└── README.md
```

## 9. Expected Outputs

The implementation is expected to produce:

- Reconstructed images for each algorithm and palette size.
- Indexed PNG files containing the reduced color palettes.
- A dataset inventory in CSV format.
- Experiment results containing quality, storage, runtime, and memory measurements.
- Tables and graphs comparing the five algorithms.
- Analysis of algorithm performance across different image content.

## 10. Implementation Plan

| Phase | Tasks |
|---|---|
| 1. Dataset preparation | Select, download, inspect, and inventory datasets |
| 2. Shared pipeline | Implement image loading, preprocessing, and reconstruction |
| 3. Baseline algorithms | Implement Median Cut and K-Means |
| 4. Additional algorithms | Implement GMM, DBSCAN, and BIRCH |
| 5. Experiment execution | Run algorithms across images and palette sizes |
| 6. Evaluation | Calculate quality, storage, runtime, and memory metrics |
| 7. Analysis | Compare results, investigate failure cases, and identify trade-offs |
| 8. Reporting | Prepare the final report and presentation |

## 11. Project Status

- [ ] Select and inspect the three datasets.
- [ ] Create the dataset inventory.
- [ ] Implement the image loader.
- [ ] Implement RGB preprocessing.
- [ ] Implement the common quantization pipeline.
- [ ] Implement Median Cut.
- [ ] Implement K-Means.
- [ ] Implement GMM.
- [ ] Implement DBSCAN.
- [ ] Implement BIRCH.
- [ ] Implement indexed PNG encoding.
- [ ] Implement evaluation metrics.
- [ ] Run controlled experiments.
- [ ] Analyze and report results.

## 12. Important Experimental Considerations

To ensure a fair comparison:

- Use the same input images for all algorithms.
- Preserve the original dimensions.
- Use the same initial color space.
- Compare the same target palette sizes.
- Use the same output encoding format.
- Document algorithm-specific parameters.
- Record random seeds and repeated runs where applicable.
- Measure actual encoded file sizes rather than estimating compression from palette size.
- Report limitations and cases where an algorithm cannot naturally produce the requested number of colors.

**Final goal:** Produce a reproducible comparison of five image color quantization approaches and identify their trade-offs in reconstruction quality, storage efficiency, and computational cost.