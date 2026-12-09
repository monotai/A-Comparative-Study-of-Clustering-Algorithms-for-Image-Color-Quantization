# A Comparative Study of Clustering Algorithms for Image Color Quantization

Using Machine Learning to compare image by find pallete then replace original colors pixel by pixel.

---
## 1. About

### Motivation

A trypical RGB image can represent over 16 million color combinationations. that is a lot of possible color of only one pixels. while in some use especially on internet some image that need to display doesn't need a high qually image just for show in small size. we know that image without thinking a bout noise there a lote of area that have simmilar color but represent by different colors, so what we doing is use those similar group to be one that can represent those all. that why in this project we use algorithm to find best set of pallete that is the collection of those cluster of colors. because doing this will destory image quality that why we not focus only on size of image but we also focus on image quality by many metric for image.

### Achievements of the approach

In this project we use main 5 approachs:
- K-means (Centroid-based partitioning)
- GMM (Probabilistic mixture model)
- DBSCAN (Density-based grouping)
- Median Cut(Recursive color-space splitting)
- BIRCH (Hierarchical, tree-based clustering)

### Limitations (cons)

### Goals and methods

> Example: Goal: real-time compression. Methods: pruning, quantisation, knowledge distillation.

### Keywords

> Example: `usable`, `real-time`, `runs in browser`

### Status

In Progress

### Course or context

Made for Course Fundamental Machine Learning by Ms. Kim Sokhey.

## 2. Repository Structure

Project Structure

```
project/
├── src/          # main code
├── experiments/  # experiment scripts and notebooks
├── results/      # output images, tables, logs
├── data/         # input images (not in git)
└── README.md
```

|Folder / file|What it does|How to use|
|---|---|---|
|`src/`|Model and training code|`python src/train.py`|
|`experiments/`|Compare settings|Run notebooks in order|
|`results/`|Saved outputs|Open `results/table.md`|

---

## 3. Installation

### Dependencies

> Example: Python 3.10, PyTorch 2.x, CompressAI

### Steps

1. Clone the repo
    
    ```bash
    git clone https://github.com/user/repo.git && cd repo
    ```
    
2. Create an environment and install
    
    ```bash
    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    ```
    
3. (Optional) Extra setup, for example installing Rust or Ubuntu packages.

### Optional settings

> Example: set `--quality 3` for smaller files, or `--device cpu` if no GPU.

---

## 4. Usage

### Compression

- Put images in: `data/input/`
- Run:
    
    ```bash
    python compress.py data/input/cat.png
    ```
    
- Explanation: encodes the image into a small bitstream file.

### Decompression

- Output goes to: `data/output/`
- Run:
    
    ```bash
    python decompress.py data/output/cat.bin
    ```
    
- Explanation: rebuilds the image from the bitstream.

### Debugging (optional)

> Example: run the autoencoder alone to check reconstruction without entropy coding.

---

## 5. How It Works

### Training steps

1. Image goes through the encoder to get features.
2. Features are quantized (or noise is added during training).
3. Decoder reconstructs the image.
4. Loss = distortion + rate (bits).

_Why these settings?_ Explain each important choice.

> Example: Noise is added in training because rounding has no gradient.

### Testing steps

1. Load the trained weights.
2. Compress and decompress the test set.
3. Measure PSNR, MS-SSIM and bits per pixel.

### Source information

Link the paper or idea each part is based on.

---

## 6. Experiments

|Script|Question it answers|Run|
|---|---|---|
|`exp_quality.py`|How does quality level change size?|`python exp_quality.py`|

## 7. Results

- Folder: `results/`
- Short summary or a comparison figure.

> Example: Our model uses 20% fewer bits than JPEG at the same PSNR.

---

## 8. Testing

```bash
pytest
```

Recommended version: Python 3.10+

---

## 9. Related Links

Group links by topic.

**Learned Image Compression**

- Paper title: link

**Knowledge Distillation**

- Paper title: link

**Metrics**

- PSNR, MS-SSIM, BD-rate: link

**Tools**

- CompressAI, Weights and Biases: link

---

## 10. Acknowledgment

- Based on: original repo or paper
- What we changed: short list
- More info: link

---

## 11. Contributing (optional)

- Set up hooks before committing:
    
    ```bash
    pre-commit install
    ```
    
- General note: feel free to use and adapt this code.

---
## 13. Authors and Contact

- Name (role) , email
- Supervisor: name

## 14. License

MIT