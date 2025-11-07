"""Generate quick-look figures for WMH/PVS outputs."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import nibabel as nib
import numpy as np

from cvd_pipeline.utils.io import ensure_dir


def _load_slice(volume_path: Path, axis: int = 2, index: int | None = None) -> np.ndarray:
    image = nib.load(str(volume_path))
    data = image.get_fdata()
    if index is None:
        index = data.shape[axis] // 2
    if axis == 0:
        slice_data = data[index, :, :]
    elif axis == 1:
        slice_data = data[:, index, :]
    else:
        slice_data = data[:, :, index]
    slice_data = np.rot90(slice_data)
    return slice_data.astype(np.float32)


def _normalize(slice_data: np.ndarray) -> np.ndarray:
    slice_min = slice_data.min()
    slice_max = slice_data.max()
    if slice_max - slice_min < 1e-6:
        return np.zeros_like(slice_data)
    return (slice_data - slice_min) / (slice_max - slice_min)


def generate_quicklook(subject_dir: Path, output_path: Path | None = None) -> Path:
    """Create a PNG figure showing FLAIR, WMH overlay, and PVS overlay."""

    subject_dir = Path(subject_dir)
    summary_path = subject_dir / "summary.json"
    if not summary_path.exists():
        raise FileNotFoundError(f"summary.json not found under {subject_dir}")

    with summary_path.open("r", encoding="utf-8") as fh:
        summary = json.load(fh)

    flair_path = Path(summary["preprocessing"]["flair"]).resolve()
    wmh_path = Path(summary["wmh"]["mask"]).resolve()
    pvs_path = Path(summary["pvs"]["mask"]).resolve()

    flair_slice = _normalize(_load_slice(flair_path))
    wmh_slice = _load_slice(wmh_path)
    pvs_slice = _load_slice(pvs_path)

    if output_path is None:
        output_dir = ensure_dir(subject_dir / "reports")
        output_path = output_dir / "quicklook.png"
    else:
        output_path = Path(output_path)
        ensure_dir(output_path.parent)

    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    axes[0].imshow(flair_slice, cmap="gray")
    axes[0].set_title("FLAIR (mid axial)")

    axes[1].imshow(flair_slice, cmap="gray")
    axes[1].imshow(np.ma.masked_where(wmh_slice <= 0, wmh_slice), cmap="autumn", alpha=0.7)
    axes[1].set_title("WMH mask overlay")

    axes[2].imshow(flair_slice, cmap="gray")
    axes[2].imshow(np.ma.masked_where(pvs_slice <= 0, pvs_slice), cmap="cool", alpha=0.7)
    axes[2].set_title("PVS detections")

    for ax in axes:
        ax.axis("off")

    fig.suptitle(f"Subject {subject_dir.name}", fontsize=14)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path
