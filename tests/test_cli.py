import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

try:
    from click.testing import CliRunner
    from cvd_pipeline.cli import main
except ImportError:  # pragma: no cover - environment-dependent
    CliRunner = None
    main = None


class CLITests(unittest.TestCase):
    def test_cli_info(self):
        if CliRunner is None or main is None:
            self.skipTest("Click is not installed")
        runner = CliRunner()
        result = runner.invoke(main, ["info"])
        self.assertEqual(result.exit_code, 0)
        self.assertIn("cvd-pipeline", result.output.lower())


if __name__ == "__main__":
    unittest.main()
