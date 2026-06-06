from __future__ import annotations

import ipaddress
import re
from pathlib import Path
from urllib.parse import urlparse

from .models import Indicator
from .normalize import normalize_domain, normalize_email, normalize_url, refang, strip_trailing_punctuation


HASH_RE = re.compile(r"(?<![A-Fa-f0-9])([A-Fa-f0-9]{32}|[A-Fa-f0-9]{40}|[A-Fa-f0-9]{64})(?![A-Fa-f0-9])")
IPV4_RE = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")
URL_RE = re.compile(r"\bhttps?://[^\s<>'\"]+", re.IGNORECASE)
EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,63}\b", re.IGNORECASE)
DOMAIN_RE = re.compile(r"\b(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,63}\b", re.IGNORECASE)

VALID_TYPES = {"ipv4", "domain", "url", "email", "md5", "sha1", "sha256"}


def extract_from_paths(paths: list[Path], include_private_ip: bool = False) -> list[Indicator]:
    indicators: list[Indicator] = []
    for path in paths:
        indicators.extend(extract_from_text(path.read_text(encoding="utf-8"), source=str(path), include_private_ip=include_private_ip))
    return dedupe(indicators)


def extract_from_text(text: str, source: str = "<stdin>", include_private_ip: bool = False) -> list[Indicator]:
    indicators: list[Indicator] = []
    for line_number, raw_line in enumerate(text.splitlines(), 1):
        line = refang(raw_line)
        url_spans: list[tuple[int, int]] = []
        email_spans: list[tuple[int, int]] = []

        for match in URL_RE.finditer(line):
            original = strip_trailing_punctuation(match.group(0))
            value = normalize_url(original)
            parsed = urlparse(value)
            if parsed.scheme and parsed.netloc:
                url_spans.append(match.span())
                indicators.append(Indicator("url", original, value, source, line_number, ("network",)))

        for match in EMAIL_RE.finditer(line):
            value = normalize_email(match.group(0))
            email_spans.append(match.span())
            indicators.append(Indicator("email", match.group(0), value, source, line_number, ("identity",)))

        for match in IPV4_RE.finditer(line):
            value = strip_trailing_punctuation(match.group(0))
            try:
                address = ipaddress.ip_address(value)
            except ValueError:
                continue
            tags = classify_ip(address)
            if not include_private_ip and "private-ip" in tags:
                continue
            indicators.append(Indicator("ipv4", match.group(0), str(address), source, line_number, tags))

        for match in HASH_RE.finditer(line):
            value = match.group(1).lower()
            hash_type = hash_type_for(value)
            indicators.append(Indicator(hash_type, match.group(1), value, source, line_number, ("hash", hash_type)))

        for match in DOMAIN_RE.finditer(line):
            if is_inside_spans(match.start(), url_spans) or is_inside_spans(match.start(), email_spans):
                continue
            value = normalize_domain(match.group(0))
            if is_probable_domain(value):
                indicators.append(Indicator("domain", match.group(0), value, source, line_number, ("network",)))

    return dedupe(indicators)


def dedupe(indicators: list[Indicator]) -> list[Indicator]:
    seen: set[tuple[str, str]] = set()
    result: list[Indicator] = []
    for indicator in indicators:
        key = (indicator.type, indicator.normalized)
        if key in seen:
            continue
        seen.add(key)
        result.append(indicator)
    return sorted(result, key=lambda item: (item.type, item.normalized, item.source, item.line))


def classify_ip(address: ipaddress._BaseAddress) -> tuple[str, ...]:
    tags = ["network"]
    if address.is_private:
        tags.append("private-ip")
    elif address.is_loopback:
        tags.append("loopback-ip")
    elif address.is_multicast:
        tags.append("multicast-ip")
    elif address.is_reserved:
        tags.append("reserved-ip")
    elif address.is_unspecified:
        tags.append("unspecified-ip")
    else:
        tags.append("public-ip")
    return tuple(tags)


def hash_type_for(value: str) -> str:
    if len(value) == 32:
        return "md5"
    if len(value) == 40:
        return "sha1"
    return "sha256"


def is_inside_spans(position: int, spans: list[tuple[int, int]]) -> bool:
    return any(start <= position < end for start, end in spans)


def is_probable_domain(value: str) -> bool:
    if len(value) > 253 or ".." in value:
        return False
    if value.startswith("-") or value.endswith("-"):
        return False
    if re.fullmatch(r"(?:\d+\.)+\d+", value):
        return False
    labels = value.split(".")
    if len(labels) < 2:
        return False
    tld = labels[-1]
    if not tld.isalpha() or len(tld) < 2:
        return False
    return all(0 < len(label) <= 63 and not label.startswith("-") and not label.endswith("-") for label in labels)
