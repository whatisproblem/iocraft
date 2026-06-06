from __future__ import annotations

import re


REFANG_REPLACEMENTS = [
    (re.compile(r"hxxps", re.IGNORECASE), "https"),
    (re.compile(r"hxxp", re.IGNORECASE), "http"),
    (re.compile(r"\[\.\]|\(\.\)|\{\.}|\s+\.\s+"), "."),
    (re.compile(r"\[:\]|\(:\)|\{:}"), ":"),
    (re.compile(r"\[/\]|\(/+\)|\{/}"), "/"),
]


def refang(text: str) -> str:
    result = text
    for pattern, replacement in REFANG_REPLACEMENTS:
        result = pattern.sub(replacement, result)
    return result


def defang(value: str) -> str:
    result = value
    result = re.sub(r"^https://", "hxxps://", result, flags=re.IGNORECASE)
    result = re.sub(r"^http://", "hxxp://", result, flags=re.IGNORECASE)
    result = result.replace("@", "[@]")
    result = result.replace(".", "[.]")
    return result


def strip_trailing_punctuation(value: str) -> str:
    return value.strip().rstrip(".,;:!?)\\]}'\"")


def normalize_domain(value: str) -> str:
    return strip_trailing_punctuation(refang(value)).lower().strip(".")


def normalize_url(value: str) -> str:
    return strip_trailing_punctuation(refang(value))


def normalize_email(value: str) -> str:
    return strip_trailing_punctuation(refang(value)).lower()
