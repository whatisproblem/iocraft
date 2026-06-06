from __future__ import annotations

import unittest
from pathlib import Path

from iocraft.extractors import classify_ip, extract_from_paths, extract_from_text
import ipaddress


ROOT = Path(__file__).resolve().parents[1]


class ExtractorTests(unittest.TestCase):
    def test_extract_report(self) -> None:
        indicators = extract_from_paths([ROOT / "examples" / "report.txt"])
        values = {(indicator.type, indicator.normalized) for indicator in indicators}
        self.assertIn(("url", "https://login-update.example/collect?session=abc123"), values)
        self.assertIn(("email", "attacker@example.net"), values)
        self.assertIn(("domain", "cdn.bad-example.org"), values)
        self.assertNotIn(("domain", "example.net"), values)
        self.assertIn(("ipv4", "93.184.216.34"), values)
        self.assertIn(("md5", "d41d8cd98f00b204e9800998ecf8427e"), values)
        self.assertIn(("sha256", "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"), values)

    def test_private_ip_filtered_by_default(self) -> None:
        indicators = extract_from_text("public 8.8.8.8 private 10.0.0.1")
        values = {(indicator.type, indicator.normalized) for indicator in indicators}
        self.assertIn(("ipv4", "8.8.8.8"), values)
        self.assertNotIn(("ipv4", "10.0.0.1"), values)

    def test_private_ip_can_be_included(self) -> None:
        indicators = extract_from_text("private 10.0.0.1", include_private_ip=True)
        self.assertEqual(indicators[0].normalized, "10.0.0.1")
        self.assertIn("private-ip", indicators[0].tags)

    def test_dedupe(self) -> None:
        indicators = extract_from_text("evil.example evil[.]example")
        domains = [indicator for indicator in indicators if indicator.type == "domain"]
        self.assertEqual(len(domains), 1)

    def test_ip_classification_prefers_specific_tags(self) -> None:
        cases = {
            "127.0.0.1": "loopback-ip",
            "0.0.0.0": "unspecified-ip",
            "224.0.0.1": "multicast-ip",
            "240.0.0.1": "reserved-ip",
            "10.0.0.1": "private-ip",
            "8.8.8.8": "public-ip",
        }
        for value, expected_tag in cases.items():
            with self.subTest(value=value):
                self.assertIn(expected_tag, classify_ip(ipaddress.ip_address(value)))


if __name__ == "__main__":
    unittest.main()
