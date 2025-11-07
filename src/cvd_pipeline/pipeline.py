"""High-level orchestration of the CVD imaging pipeline."""

from __future__ import annotations

import subprocess
from dataclasses import asdict
from pathlib import Path

from cvd_pipeline.config import PipelineConfig
from cvd_pipeline.preprocessing.workflow import preprocess_subject
from cvd_pipeline.segmentation import segment_wmh
from cvd_pipeline.pvs import detect_pvs, summarize_pvs
from cvd_pipeline.utils.io import dump_json, ensure_dir
from cvd_pipeline.utils.logging import get_logger

log = get_logger(__name__)


def run_pipeline(
    t1: Path,
    flair: Path,
    t2: Path,
    subject_id: str,
    config: PipelineConfig,
) -> Path:
    """Execute the full pipeline."""

    work_dir = ensure_dir(config.work_dir / subject_id)
    preprocess_dir = ensure_dir(work_dir / "preprocessed")
    preprocess = preprocess_subject(t1, flair, t2, preprocess_dir, config)
    preprocess_dict = {k: str(v) for k, v in asdict(preprocess).items()}

    segmentation_dir = ensure_dir(work_dir / "wmh")
    segmentation = segment_wmh(preprocess.flair, preprocess.flair_mask, segmentation_dir, config)

    pvs_dir = ensure_dir(work_dir / "pvs")
    pvs = detect_pvs(preprocess.t2_registered, preprocess.flair_mask, pvs_dir, config)
    pvs_summary = summarize_pvs(pvs["mask"])
    dump_json(pvs_summary.to_dict(), work_dir / "pvs_summary.json")

    matlab_results = run_matlab_quantification(subject_id, work_dir, config)
    outputs = {
        "preprocessing": preprocess_dict,
        "wmh": {k: str(v) for k, v in segmentation.items()},
        "pvs": {k: str(v) for k, v in pvs.items()},
        "pvs_summary": pvs_summary.to_dict(),
        "matlab": matlab_results,
    }

    dump_json(outputs, work_dir / "summary.json")
    return work_dir


def run_matlab_quantification(subject_id: str, work_dir: Path, config: PipelineConfig) -> dict[str, str]:
    """Invoke MATLAB quantification scripts if enabled."""

    if not config.matlab.enable:
        log.info("Skipping MATLAB quantification (disabled)")
        return {"status": "disabled"}

    script_dir = config.matlab.script_dir or Path.cwd() / "matlab"
    script = script_dir / "quantification" / "run_quantification.m"
    if not script.exists():
        log.warning("MATLAB quantification script not found at %s", script)
        return {"status": "missing_script", "script": str(script)}

    cmd = [
        "matlab",
        "-batch",
        f"addpath('{script_dir}'); run_quantification('{subject_id}','{work_dir.as_posix()}'); exit",
    ]
    log.info("Calling MATLAB: %s", " ".join(cmd))
    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as exc:
        log.error("MATLAB quantification failed: %s", exc.stderr)
        return {"status": "failed", "stderr": exc.stderr}

    return {"status": "completed"}
