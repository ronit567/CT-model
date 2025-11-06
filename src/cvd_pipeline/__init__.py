"""
cvd_pipeline
------------

Hybrid MATLAB–Python workflow for cerebrovascular disease imaging analytics.
"""

from importlib.metadata import version, PackageNotFoundError

__all__ = ["__version__"]


def _detect_version() -> str:
    try:
        return version("cvd-pipeline")
    except PackageNotFoundError:  # pragma: no cover - best effort
        return "0.0.0"


__version__ = _detect_version()
