from __future__ import annotations

import csv
import io
import json

from .models import Indicator
from .normalize import defang


def render(indicators: list[Indicator], output_format: str, defang_output: bool = False) -> str:
    if output_format == "json":
        return render_json(indicators, defang_output)
    if output_format == "csv":
        return render_csv(indicators, defang_output)
    if output_format == "markdown":
        return render_markdown(indicators, defang_output)
    return render_table(indicators, defang_output)


def safe_value(indicator: Indicator, defang_output: bool) -> str:
    return defang(indicator.normalized) if defang_output else indicator.normalized


def render_json(indicators: list[Indicator], defang_output: bool) -> str:
    return json.dumps(
        [indicator.to_dict(safe=safe_value(indicator, defang_output)) for indicator in indicators],
        indent=2,
        sort_keys=True,
    )


def render_csv(indicators: list[Indicator], defang_output: bool) -> str:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=["type", "value", "normalized", "safe", "source", "line", "tags"])
    writer.writeheader()
    for indicator in indicators:
        row = indicator.to_dict(safe=safe_value(indicator, defang_output))
        row["tags"] = ",".join(row["tags"])
        writer.writerow(row)
    return buffer.getvalue().rstrip()


def render_markdown(indicators: list[Indicator], defang_output: bool) -> str:
    lines = [
        "| Type | Value | Source | Line | Tags |",
        "|---|---|---|---:|---|",
    ]
    for indicator in indicators:
        lines.append(
            "| {type} | `{value}` | {source} | {line} | {tags} |".format(
                type=indicator.type,
                value=escape_md(safe_value(indicator, defang_output)),
                source=escape_md(indicator.source),
                line=indicator.line,
                tags=escape_md(", ".join(indicator.tags)),
            )
        )
    return "\n".join(lines)


def render_table(indicators: list[Indicator], defang_output: bool) -> str:
    headers = ["type", "value", "source", "line", "tags"]
    rows = [
        [
            indicator.type,
            safe_value(indicator, defang_output),
            indicator.source,
            str(indicator.line),
            ",".join(indicator.tags),
        ]
        for indicator in indicators
    ]
    widths = [len(header) for header in headers]
    for row in rows:
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], len(cell))
    lines = [format_row(headers, widths), format_row(["-" * width for width in widths], widths)]
    lines.extend(format_row(row, widths) for row in rows)
    return "\n".join(lines)


def format_row(row: list[str], widths: list[int]) -> str:
    return "  ".join(cell.ljust(widths[index]) for index, cell in enumerate(row))


def escape_md(value: str) -> str:
    return value.replace("|", "\\|")
