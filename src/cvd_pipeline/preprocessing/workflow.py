"""High-level preprocessing workflow."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from cvd_pipeline.config import PipelineConfig
from cvd_pipeline.preprocessing.bias_correction import n4_bias_correct, normalize_intensity
from cvd_pipeline.preprocessing.registration import rigid_affine_register
from cvd_pipeline.preprocessing.skull_strip import brain_extraction
from cvd_pipeline.utils.io import ensure_dir
from cvd_pipeline.utils.logging import get_logger

log = get_logger(__name__)


@dataclass(slots=True)
class PreprocessResult:
    flair: Path
    flair_mask: Path
    t1_registered: Path
    t2_registered: Path


def preprocess_subject(
    t1_path: Path,
    flair_path: Path,
    t2_path: Path,
    out_dir: Path,
    config: PipelineConfig,
) -> PreprocessResult:
    """Run preprocessing for a single subject."""

    ensure_dir(out_dir)
    log.info("Starting preprocessing for %s", flair_path.parent.name)

    flair_bias = out_dir / "flair_biascorr.nii.gz"
    flair_norm = out_dir / "flair_preproc.nii.gz"
    flair_masked = out_dir / "flair_brain.nii.gz"
    flair_mask = out_dir / "flair_brain_mask.nii.gz"

    n4_bias_correct(flair_path, flair_bias)
    normalize_intensity(flair_bias, flair_norm)
    brain_image, brain_mask = brain_extraction(flair_norm, flair_masked, mask_out_path=flair_mask)

    t1_registered = out_dir / "t1_to_flair.nii.gz"
    t2_registered = out_dir / "t2_to_flair.nii.gz"

    t1_preproc = n4_bias_correct(t1_path, out_dir / "t1_biascorr.nii.gz")
    t2_preproc = n4_bias_correct(t2_path, out_dir / "t2_biascorr.nii.gz")

    rigid_affine_register(flair_norm, t1_preproc, t1_registered, metric=config.registration.metric)
    rigid_affine_register(flair_norm, t2_preproc, t2_registered, metric=config.registration.metric)

    log.info("Finished preprocessing for %s", flair_path.parent.name)
    return PreprocessResult(
        flair=brain_image, flair_mask=brain_mask, t1_registered=t1_registered, t2_registered=t2_registered
    )
