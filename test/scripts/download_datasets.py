"""
Download image datasets for the Image Color Quantization project.

Supported datasets:
- Kodak Lossless True Color Image Suite
- DIV2K HR (official ETH Zurich source)
- USC-SIPI selected volume archives

Usage examples:
    python scripts/download_datasets.py --datasets kodak
    python scripts/download_datasets.py --datasets div2k
    python scripts/download_datasets.py --datasets usc-sipi
    python scripts/download_datasets.py --datasets kodak div2k usc-sipi

Optional selections:
    python scripts/download_datasets.py --datasets div2k --div2k-splits train
    python scripts/download_datasets.py --datasets usc-sipi --sipi-volumes aerials misc

Install:
    pip install requests
"""

from __future__ import annotations

import argparse
import shutil
import sys
import zipfile
from pathlib import Path
from urllib.parse import urlparse

import requests


# Project root is the parent directory of this script's "scripts" folder.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATASET_DIR = PROJECT_ROOT / "datasets"

KODAK_BASE_URL = "https://r0k.us/graphics/kodak/kodak"

DIV2K_BASE_URL = "https://data.vision.ee.ethz.ch/cvl/DIV2K"

SIPI_BASE_URL = "https://sipi.usc.edu/database"

# USC-SIPI volume archive names available from the official database.
SIPI_VOLUMES = {
    "aerials": "aerials.zip",
    "misc": "misc.zip",
    "textures": "textures.zip",
}

USER_AGENT = "ImageColorQuantizationDatasetDownloader/1.0"
CHUNK_SIZE = 1024 * 1024  # 1 MB


def download_file(url: str, destination: Path) -> bool | None:
    """
    Download one file.

    Returns:
        True: downloaded successfully
        None: skipped because the destination already exists
        False: download failed

    A temporary .part file prevents an interrupted transfer from being
    mistaken for a complete file.
    """
    destination.parent.mkdir(parents=True, exist_ok=True)

    if destination.exists() and destination.stat().st_size > 0:
        print(f"[SKIP] Already exists: {destination}")
        return None

    temporary_file = destination.with_name(destination.name + ".part")

    # Remove an old incomplete download before starting again.
    if temporary_file.exists():
        temporary_file.unlink()

    print(f"[DOWNLOAD] {url}")
    print(f"           -> {destination}")

    try:
        with requests.get(
            url,
            stream=True,
            timeout=(20, 120),
            headers={"User-Agent": USER_AGENT},
        ) as response:
            response.raise_for_status()

            total_size = int(response.headers.get("content-length", 0))
            downloaded = 0

            with temporary_file.open("wb") as file:
                for chunk in response.iter_content(chunk_size=CHUNK_SIZE):
                    if not chunk:
                        continue

                    file.write(chunk)
                    downloaded += len(chunk)

                    if total_size:
                        percent = downloaded * 100 / total_size
                        print(
                            f"\r           {downloaded / (1024 ** 2):.1f} MB "
                            f"/ {total_size / (1024 ** 2):.1f} MB "
                            f"({percent:.1f}%)",
                            end="",
                            flush=True,
                        )
                    else:
                        print(
                            f"\r           {downloaded / (1024 ** 2):.1f} MB",
                            end="",
                            flush=True,
                        )

        if total_size and temporary_file.stat().st_size != total_size:
            raise IOError(
                f"Download size mismatch: expected {total_size} bytes, "
                f"received {temporary_file.stat().st_size} bytes."
            )

        temporary_file.replace(destination)
        print(f"\n[OK] Downloaded: {destination}")
        return True

    except (requests.RequestException, OSError) as error:
        print(f"\n[ERROR] Could not download {url}: {error}")

        if temporary_file.exists():
            temporary_file.unlink()

        return False


def download_kodak(dataset_dir: Path) -> tuple[int, int]:
    """Download Kodak's 24 lossless PNG images."""
    output_dir = dataset_dir / "kodak"
    output_dir.mkdir(parents=True, exist_ok=True)

    successful = 0
    skipped = 0
    failed = 0

    for image_number in range(1, 25):
        filename = f"kodim{image_number:02d}.png"
        url = f"{KODAK_BASE_URL}/{filename}"
        destination = output_dir / filename

        try:
            result = download_file(url, destination)
            if result is True:
                successful += 1
            elif result is None:
                skipped += 1
            else:
                failed += 1
        except Exception as error:
            print(f"[ERROR] {filename}: {error}")
            failed += 1

    print(
        f"\nKodak summary: {successful} downloaded, "
        f"{skipped} skipped, {failed} failed."
    )
    return successful, failed


def safe_extract_zip(archive_path: Path, destination_dir: Path) -> None:
    """
    Extract ZIP entries while preventing paths from escaping destination_dir.
    """
    destination_dir.mkdir(parents=True, exist_ok=True)
    destination_root = destination_dir.resolve()

    with zipfile.ZipFile(archive_path, "r") as archive:
        for member in archive.infolist():
            target_path = (destination_dir / member.filename).resolve()

            if target_path != destination_root and destination_root not in target_path.parents:
                raise ValueError(
                    f"Unsafe path in ZIP archive: {member.filename}"
                )

        archive.extractall(destination_dir)


def download_div2k(dataset_dir: Path, splits: list[str]) -> tuple[int, int]:
    """Download and extract selected DIV2K high-resolution ZIP archives."""
    output_dir = dataset_dir / "div2k"
    output_dir.mkdir(parents=True, exist_ok=True)

    successful = 0
    failed = 0

    split_info = {
        "train": ("DIV2K_train_HR.zip", "DIV2K_train_HR"),
        "valid": ("DIV2K_valid_HR.zip", "DIV2K_valid_HR"),
    }

    for split in splits:
        archive_name, extracted_folder = split_info[split]
        url = f"{DIV2K_BASE_URL}/{archive_name}"
        archive_path = output_dir / archive_name
        extracted_dir = output_dir / extracted_folder

        # If the extracted directory already contains files, don't extract again.
        if extracted_dir.exists() and any(extracted_dir.iterdir()):
            print(f"[SKIP] Already extracted: {extracted_dir}")
            continue

        download_file(url, archive_path)

        if not archive_path.exists():
            failed += 1
            continue

        try:
            print(f"[EXTRACT] {archive_path}")
            safe_extract_zip(archive_path, output_dir)
            print(f"[OK] Extracted into: {output_dir}")
            successful += 1
        except (zipfile.BadZipFile, OSError, ValueError) as error:
            print(f"[ERROR] Could not extract {archive_path}: {error}")
            failed += 1

    print(f"\nDIV2K summary: {successful} archive(s) extracted, {failed} failed.")
    return successful, failed


def download_usc_sipi(
    dataset_dir: Path,
    volumes: list[str],
) -> tuple[int, int]:
    """Download and extract selected USC-SIPI volume ZIP archives."""
    output_dir = dataset_dir / "usc-sipi"
    output_dir.mkdir(parents=True, exist_ok=True)

    successful = 0
    failed = 0

    for volume in volumes:
        archive_name = SIPI_VOLUMES[volume]
        url = f"{SIPI_BASE_URL}/{archive_name}"
        archive_path = output_dir / archive_name
        extracted_dir = output_dir / volume

        if extracted_dir.exists() and any(extracted_dir.iterdir()):
            print(f"[SKIP] Already extracted: {extracted_dir}")
            continue

        download_file(url, archive_path)

        if not archive_path.exists():
            failed += 1
            continue

        try:
            print(f"[EXTRACT] {archive_path}")
            safe_extract_zip(archive_path, extracted_dir)
            print(f"[OK] Extracted into: {extracted_dir}")
            successful += 1
        except (zipfile.BadZipFile, OSError, ValueError) as error:
            print(f"[ERROR] Could not extract {archive_path}: {error}")
            failed += 1

    print(
        f"\nUSC-SIPI summary: {successful} volume(s) extracted, "
        f"{failed} failed."
    )
    return successful, failed


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Download image datasets for the color quantization project."
    )

    parser.add_argument(
        "--datasets",
        nargs="+",
        choices=["kodak", "div2k", "usc-sipi"],
        required=True,
        help="One or more datasets to download.",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_DATASET_DIR,
        help=f"Dataset output directory (default: {DEFAULT_DATASET_DIR}).",
    )

    parser.add_argument(
        "--div2k-splits",
        nargs="+",
        choices=["train", "valid"],
        default=["train", "valid"],
        help="DIV2K HR splits to download (default: train valid).",
    )

    parser.add_argument(
        "--sipi-volumes",
        nargs="+",
        choices=list(SIPI_VOLUMES.keys()),
        default=["aerials", "misc"],
        help="USC-SIPI volumes to download (default: aerials misc).",
    )

    return parser.parse_args()


def main() -> int:
    args = parse_args()
    dataset_dir = args.output.expanduser().resolve()
    dataset_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 65)
    print("IMAGE COLOR QUANTIZATION - DATASET DOWNLOADER")
    print("=" * 65)
    print(f"Output directory: {dataset_dir}")
    print(f"Selected datasets: {', '.join(args.datasets)}")
    print()

    total_failed = 0

    if "kodak" in args.datasets:
        _, failed = download_kodak(dataset_dir)
        total_failed += failed

    if "div2k" in args.datasets:
        print(
            "\nNOTE: DIV2K HR archives are large. "
            "Check available disk space before downloading."
        )
        _, failed = download_div2k(dataset_dir, args.div2k_splits)
        total_failed += failed

    if "usc-sipi" in args.datasets:
        _, failed = download_usc_sipi(dataset_dir, args.sipi_volumes)
        total_failed += failed

    print("\n" + "=" * 65)
    if total_failed:
        print(f"Finished with {total_failed} error(s). Check the messages above.")
        return 1

    print("All selected dataset downloads/extractions completed.")
    print("=" * 65)
    return 0


if __name__ == "__main__":
    sys.exit(main())
