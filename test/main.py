
from test.src.data.loader import load_dataset

images = load_dataset("datasets/kodak")

print("Images loaded:", len(images))

for item in images[:3]:
    print("Filename:", item["filename"])
    print("Dimensions:", item["dimensions"])
    print("Pixel matrix:", item["pixels"].shape)
    print()
