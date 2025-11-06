import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

try:
    import yaml
except ImportError:  # pragma: no cover - dev environment only
    yaml = None

if yaml is not None:
    from cvd_pipeline.config import PipelineConfig, load_config
else:  # pragma: no cover
    PipelineConfig = None
    load_config = None


class ConfigTests(unittest.TestCase):
    def test_load_config(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            config_path = tmp_path / "config.yaml"
            if yaml is None or load_config is None:
                self.skipTest("PyYAML is not installed")
            with config_path.open("w", encoding="utf-8") as fh:
                yaml.safe_dump(
                    {
                        "work_dir": str(tmp_path / "out"),
                        "wmh": {"mode": "threshold", "probability_threshold": 0.6},
                        "pvs": {"frangi_scale_range": [0.1, 1.5]},
                        "matlab": {"enable": False},
                    },
                    fh,
                )

            cfg = load_config(config_path)
            self.assertIsInstance(cfg, PipelineConfig)
            self.assertEqual(cfg.work_dir, tmp_path / "out")
            self.assertEqual(cfg.wmh.mode, "threshold")
            self.assertFalse(cfg.matlab.enable)
            self.assertEqual(cfg.pvs.frangi_scale_range, (0.1, 1.5))


if __name__ == "__main__":
    unittest.main()
