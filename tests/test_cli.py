from __future__ import annotations

import json
import unittest
from pathlib import Path

from iocraft.cli import main


ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    def test_extract_output_file(self) -> None:
        output = ROOT / "tmp-iocs.json"
        try:
            code = main(
                [
                    "extract",
                    str(ROOT / "examples" / "report.txt"),
                    "--format",
                    "json",
                    "--output",
                    str(output),
                ]
            )
            self.assertEqual(code, 0)
            data = json.loads(output.read_text(encoding="utf-8"))
            self.assertTrue(any(item["type"] == "url" for item in data))
        finally:
            if output.exists():
                output.unlink()

    def test_unknown_type_returns_error(self) -> None:
        code = main(["extract", str(ROOT / "examples" / "report.txt"), "--types", "bogus"])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
