
from pathlib import Path
from PIL import Image
import numpy as np

SUPPORTED_FORMATS = {
    ".png", ".jpg", ".jpeg", ".tif", ".tiff"
}


def load_image(image_path):
    """Load an image and convert it to RGB."""
    image = Image.open(image_path).convert("RGB")
    return image


def image_to_pixels(image):
    """Convert an RGB image into an N x 3 pixel matrix."""
    image_array = np.asarray(image, dtype=np.uint8)

    height, width, channels = image_array.shape

    pixels = image_array.reshape(-1, 3)

    return pixels, (height, width)


def load_dataset(dataset_path):
    """Load all supported images from a dataset directory."""
    dataset_path = Path(dataset_path)

    images = []

    for path in sorted(dataset_path.rglob("*")):
        if path.suffix.lower() not in SUPPORTED_FORMATS:
            continue

        try:
            image = load_image(path)
            pixels, dimensions = image_to_pixels(image)

            images.append({
                "filename": path.name,
                "path": str(path),
                "image": image,
                "pixels": pixels,
                "dimensions": dimensions
            })

        except Exception as error:
            print(f"Skipping {path}: {error}")

    return images
