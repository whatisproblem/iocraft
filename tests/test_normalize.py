from __future__ import annotations

import unittest

from iocraft.normalize import defang, refang


class NormalizeTests(unittest.TestCase):
    def test_refang_url(self) -> None:
        self.assertEqual(refang("hxxps://evil[.]example/path"), "https://evil.example/path")

    def test_defang_url(self) -> None:
        self.assertEqual(defang("https://evil.example/path"), "hxxps://evil[.]example/path")

    def test_defang_email(self) -> None:
        self.assertEqual(defang("attacker@example.net"), "attacker[@]example[.]net")


if __name__ == "__main__":
    unittest.main()
