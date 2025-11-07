"""Command line entry points."""

from __future__ import annotations

from pathlib import Path

import click

from cvd_pipeline import __version__
from cvd_pipeline.config import load_config
from cvd_pipeline.pipeline import run_pipeline
from cvd_pipeline.utils.logging import configure_logging
from cvd_pipeline.visualization import generate_quicklook


@click.group()
@click.version_option(__version__, prog_name="cvd-pipeline")
@click.option("--debug", is_flag=True, help="Increase logging verbosity.")
def main(debug: bool) -> None:
    """Cerebrovascular disease imaging pipeline."""

    configure_logging(level=("DEBUG" if debug else "INFO"))


@main.command()
@click.option("--config", "config_path", type=click.Path(path_type=Path), required=True, help="Pipeline YAML config.")
@click.option("--subject-id", required=True, type=str, help="Subject identifier.")
@click.option("--t1", "t1_path", type=click.Path(exists=True, path_type=Path), required=True)
@click.option("--flair", "flair_path", type=click.Path(exists=True, path_type=Path), required=True)
@click.option("--t2", "t2_path", type=click.Path(exists=True, path_type=Path), required=True)
def run(config_path: Path, subject_id: str, t1_path: Path, flair_path: Path, t2_path: Path) -> None:
    """Execute pipeline for a subject."""

    config = load_config(config_path)
    run_pipeline(t1_path, flair_path, t2_path, subject_id, config)
    click.echo(f"Pipeline completed for {subject_id}")


@main.command()
def info() -> None:
    """Show package information."""

    click.echo("cvd-pipeline: automated cerebrovascular disease imaging analysis")
    click.echo(f"Version: {__version__}")


@main.command()
@click.option(
    "--subject-dir",
    type=click.Path(path_type=Path, exists=True, file_okay=False),
    required=True,
    help="Processed subject directory (e.g., data/processed/SUBJ001).",
)
@click.option(
    "--output",
    "output_path",
    type=click.Path(path_type=Path, dir_okay=False),
    help="Optional output PNG path. Defaults to <subject-dir>/reports/quicklook.png",
)
def preview(subject_dir: Path, output_path: Path | None) -> None:
    """Create a PNG overlay to visually inspect WMH/PVS outputs."""

    result_path = generate_quicklook(subject_dir, output_path)
    click.echo(f"Preview saved to {result_path}")


if __name__ == "__main__":  # pragma: no cover
    main()
