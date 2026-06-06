from __future__ import annotations

import json
import unittest

from iocraft.extractors import extract_from_text
from iocraft.output import render


class OutputTests(unittest.TestCase):
    def test_json_output(self) -> None:
        indicators = extract_from_text("hxxps://evil[.]example")
        data = json.loads(render(indicators, "json", defang_output=True))
        self.assertEqual(data[0]["safe"], "hxxps://evil[.]example")

    def test_csv_output(self) -> None:
        indicators = extract_from_text("attacker@example.net")
        output = render(indicators, "csv", defang_output=False)
        self.assertIn("type,value,normalized,safe,source,line,tags", output)
        self.assertIn("email", output)

    def test_markdown_output(self) -> None:
        indicators = extract_from_text("8.8.8.8")
        output = render(indicators, "markdown", defang_output=False)
        self.assertIn("| Type | Value | Source | Line | Tags |", output)
        self.assertIn("8.8.8.8", output)


if __name__ == "__main__":
    unittest.main()
