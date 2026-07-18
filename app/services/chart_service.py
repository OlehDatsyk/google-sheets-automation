"""
Chart service.

Generates lightweight, dependency-free SVG charts (bar, line, pie) directly
as strings. Avoiding matplotlib/plotly keeps the repository small and the
dependency surface minimal, per project constraints.
"""

from __future__ import annotations

import logging
import math

from app.core.exceptions import ReportGenerationError
from app.domain.models import SheetData

logger = logging.getLogger(__name__)

_WIDTH = 640
_HEIGHT = 400
_PADDING = 50
_PALETTE = [
    "#4C6EF5", "#12B886", "#FA5252", "#FAB005", "#7950F2",
    "#15AABF", "#E64980", "#82C91E", "#FD7E14", "#228BE6",
]


def _extract_series(
    sheet_data: SheetData, category_column: str, value_column: str
) -> tuple[list[str], list[float]]:
    if category_column not in sheet_data.headers:
        raise ReportGenerationError(f"Column '{category_column}' not found in sheet headers.")
    if value_column not in sheet_data.headers:
        raise ReportGenerationError(f"Column '{value_column}' not found in sheet headers.")

    cat_idx = sheet_data.headers.index(category_column)
    val_idx = sheet_data.headers.index(value_column)

    labels: list[str] = []
    values: list[float] = []
    for row in sheet_data.rows:
        if cat_idx >= len(row) or val_idx >= len(row):
            continue
        raw_value = row[val_idx].replace(",", "").replace("$", "").replace("%", "").strip()
        try:
            values.append(float(raw_value))
        except ValueError:
            continue
        labels.append(row[cat_idx])

    if not values:
        raise ReportGenerationError(
            f"No numeric data found in column '{value_column}' to build a chart."
        )
    return labels, values


def _svg_header(title: str) -> str:
    return (
        f'<svg viewBox="0 0 {_WIDTH} {_HEIGHT}" xmlns="http://www.w3.org/2000/svg" '
        f'font-family="Arial, Helvetica, sans-serif">'
        f'<rect width="{_WIDTH}" height="{_HEIGHT}" fill="#ffffff"/>'
        f'<text x="{_WIDTH / 2}" y="24" text-anchor="middle" font-size="16" '
        f'font-weight="bold" fill="#1a1a1a">{title}</text>'
    )


def _bar_chart_svg(labels: list[str], values: list[float], title: str) -> str:
    max_val = max(values) or 1.0
    chart_width = _WIDTH - 2 * _PADDING
    chart_height = _HEIGHT - 2 * _PADDING - 20
    bar_width = chart_width / max(len(values), 1) * 0.6
    gap = chart_width / max(len(values), 1)

    bars = []
    for i, (label, value) in enumerate(zip(labels, values)):
        bar_height = (value / max_val) * chart_height
        x = _PADDING + i * gap + (gap - bar_width) / 2
        y = _HEIGHT - _PADDING - bar_height
        color = _PALETTE[i % len(_PALETTE)]
        bars.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_width:.1f}" '
            f'height="{bar_height:.1f}" fill="{color}" rx="3"/>'
            f'<text x="{x + bar_width / 2:.1f}" y="{y - 6:.1f}" text-anchor="middle" '
            f'font-size="11" fill="#333">{value:g}</text>'
            f'<text x="{x + bar_width / 2:.1f}" y="{_HEIGHT - _PADDING + 16}" '
            f'text-anchor="middle" font-size="10" fill="#555">{_truncate(label)}</text>'
        )

    axis = (
        f'<line x1="{_PADDING}" y1="{_HEIGHT - _PADDING}" x2="{_WIDTH - _PADDING}" '
        f'y2="{_HEIGHT - _PADDING}" stroke="#ccc" stroke-width="1"/>'
    )
    return _svg_header(title) + axis + "".join(bars) + "</svg>"


def _line_chart_svg(labels: list[str], values: list[float], title: str) -> str:
    max_val = max(values) or 1.0
    min_val = min(min(values), 0.0)
    span = (max_val - min_val) or 1.0
    chart_width = _WIDTH - 2 * _PADDING
    chart_height = _HEIGHT - 2 * _PADDING - 20
    step = chart_width / max(len(values) - 1, 1)

    points = []
    circles = []
    for i, value in enumerate(values):
        x = _PADDING + i * step
        y = _HEIGHT - _PADDING - ((value - min_val) / span) * chart_height
        points.append(f"{x:.1f},{y:.1f}")
        circles.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="#4C6EF5"/>')

    labels_svg = "".join(
        f'<text x="{_PADDING + i * step:.1f}" y="{_HEIGHT - _PADDING + 16}" '
        f'text-anchor="middle" font-size="10" fill="#555">{_truncate(label)}</text>'
        for i, label in enumerate(labels)
    )
    axis = (
        f'<line x1="{_PADDING}" y1="{_HEIGHT - _PADDING}" x2="{_WIDTH - _PADDING}" '
        f'y2="{_HEIGHT - _PADDING}" stroke="#ccc" stroke-width="1"/>'
    )
    polyline = f'<polyline points="{" ".join(points)}" fill="none" stroke="#4C6EF5" stroke-width="2"/>'
    return _svg_header(title) + axis + polyline + "".join(circles) + labels_svg + "</svg>"


def _pie_chart_svg(labels: list[str], values: list[float], title: str) -> str:
    total = sum(values) or 1.0
    cx, cy, r = _WIDTH / 2 - 60, _HEIGHT / 2 + 5, 130
    start_angle = -math.pi / 2
    slices = []
    legend = []

    for i, (label, value) in enumerate(zip(labels, values)):
        fraction = value / total
        end_angle = start_angle + fraction * 2 * math.pi
        x1, y1 = cx + r * math.cos(start_angle), cy + r * math.sin(start_angle)
        x2, y2 = cx + r * math.cos(end_angle), cy + r * math.sin(end_angle)
        large_arc = 1 if (end_angle - start_angle) > math.pi else 0
        color = _PALETTE[i % len(_PALETTE)]
        slices.append(
            f'<path d="M{cx},{cy} L{x1:.1f},{y1:.1f} A{r},{r} 0 {large_arc} 1 '
            f'{x2:.1f},{y2:.1f} Z" fill="{color}" stroke="#fff" stroke-width="1.5"/>'
        )
        legend_y = 60 + i * 20
        legend.append(
            f'<rect x="{_WIDTH - 170}" y="{legend_y}" width="12" height="12" fill="{color}"/>'
            f'<text x="{_WIDTH - 152}" y="{legend_y + 10}" font-size="11" fill="#333">'
            f"{_truncate(label, 18)} ({fraction * 100:.1f}%)</text>"
        )
        start_angle = end_angle

    return _svg_header(title) + "".join(slices) + "".join(legend) + "</svg>"


def _truncate(text: str, length: int = 10) -> str:
    return text if len(text) <= length else text[: length - 1] + "\u2026"


class ChartService:
    """Generates SVG charts from spreadsheet data."""

    def generate(
        self,
        sheet_data: SheetData,
        category_column: str,
        value_column: str,
        chart_type: str = "bar",
        title: str | None = None,
    ) -> tuple[list[tuple[str, float]], str]:
        labels, values = _extract_series(sheet_data, category_column, value_column)
        chart_title = title or f"{value_column} by {category_column}"

        builders = {
            "bar": _bar_chart_svg,
            "line": _line_chart_svg,
            "pie": _pie_chart_svg,
        }
        builder = builders.get(chart_type)
        if builder is None:
            raise ReportGenerationError(f"Unsupported chart_type '{chart_type}'.")

        svg = builder(labels, values, chart_title)
        logger.info("Generated %s chart with %d data points", chart_type, len(values))
        return list(zip(labels, values)), svg
