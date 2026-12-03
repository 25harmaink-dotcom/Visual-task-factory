"""Person B component: deterministic bar-chart rendering to PNG files."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from .task_generator import MAX_CATEGORIES, MIN_CATEGORIES


def _validate_non_empty_string(value: Any, field_name: str) -> str:
    """Validate that a field is a non-empty string."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty string, got {value!r}.")
    return value.strip()


def _validate_render_chart_data(
    chart_data: Any,
) -> tuple[str, str, str, list[str], list[int | float]]:
    """Strictly validate chart_data for rendering, raising ValueError on issues."""
    if not isinstance(chart_data, dict):
        raise ValueError(
            f"chart_data must be a dict, got {type(chart_data).__name__}."
        )

    if chart_data.get("chart_type") != "bar":
        raise ValueError(
            f"chart_data['chart_type'] must be 'bar', got {chart_data.get('chart_type')!r}."
        )

    title = _validate_non_empty_string(chart_data.get("title"), "chart_data['title']")
    x_label = _validate_non_empty_string(
        chart_data.get("x_label"), "chart_data['x_label']"
    )
    y_label = _validate_non_empty_string(
        chart_data.get("y_label"), "chart_data['y_label']"
    )

    if "categories" not in chart_data or "values" not in chart_data:
        raise ValueError("chart_data must include 'categories' and 'values' keys.")

    raw_categories = chart_data["categories"]
    raw_values = chart_data["values"]

    if not isinstance(raw_categories, list):
        raise ValueError("chart_data['categories'] must be a list of strings.")
    if not isinstance(raw_values, list):
        raise ValueError("chart_data['values'] must be a list of numbers.")

    if not (MIN_CATEGORIES <= len(raw_categories) <= MAX_CATEGORIES):
        raise ValueError(
            f"chart_data['categories'] must contain between {MIN_CATEGORIES} and "
            f"{MAX_CATEGORIES} items, got {len(raw_categories)}."
        )

    if len(raw_categories) != len(raw_values):
        raise ValueError(
            "chart_data 'categories' and 'values' must have the same length "
            f"({len(raw_categories)} != {len(raw_values)})."
        )

    categories: list[str] = []
    seen: set[str] = set()
    for index, cat in enumerate(raw_categories):
        if not isinstance(cat, str) or not cat.strip():
            raise ValueError(
                f"Category at index {index} must be a non-empty string, got {cat!r}."
            )
        if cat in seen:
            raise ValueError(f"Duplicate category name found: {cat!r}.")
        seen.add(cat)
        categories.append(cat)

    values: list[int | float] = []
    for index, val in enumerate(raw_values):
        if isinstance(val, bool) or not isinstance(val, (int, float)):
            raise ValueError(
                f"Value at index {index} must be a positive number, got {val!r}."
            )
        if not math.isfinite(val) or val <= 0:
            raise ValueError(
                f"Value at index {index} must be a finite positive number (> 0), "
                f"got {val!r}."
            )
        values.append(val)

    return title, x_label, y_label, categories, values


def _validate_output_path(output_path: Any) -> Path:
    """Validate and coerce output_path into a Path object."""
    if isinstance(output_path, Path):
        if not str(output_path).strip():
            raise ValueError("output_path must not be empty.")
        return output_path
    if isinstance(output_path, str):
        if not output_path.strip():
            raise ValueError("output_path must not be empty.")
        return Path(output_path)
    raise ValueError(
        f"output_path must be a str or Path, got {type(output_path).__name__}."
    )


def _create_chart_figure(chart_data: dict[str, Any]) -> tuple[Figure, Axes]:
    """Validate chart_data and build the matplotlib Figure and Axes."""
    title, x_label, y_label, categories, values = _validate_render_chart_data(
        chart_data
    )

    num_categories = len(categories)
    max_label_len = max(len(cat) for cat in categories)
    rotate_labels = num_categories > 6 or max_label_len > 9

    fig_width = max(7.5, num_categories * 1.05 + 2.2)
    fig_height = 5.8 if rotate_labels else 5.2

    fig, ax = plt.subplots(figsize=(fig_width, fig_height), dpi=150)
    x_positions = list(range(num_categories))

    ax.bar(
        x_positions,
        values,
        width=0.6,
        color="#2563EB",
        edgecolor="#1E40AF",
        linewidth=0.8,
        zorder=3,
    )

    ax.set_title(title, fontsize=14, fontweight="bold", pad=14)
    ax.set_xlabel(x_label, fontsize=11, labelpad=10)
    ax.set_ylabel(y_label, fontsize=11, labelpad=10)

    ax.set_xticks(x_positions)
    if rotate_labels:
        ax.set_xticklabels(
            categories,
            fontsize=10,
            rotation=35,
            ha="right",
            rotation_mode="anchor",
        )
    else:
        ax.set_xticklabels(categories, fontsize=10, ha="center")

    ax.tick_params(axis="y", labelsize=10)
    ax.set_ylim(0, max(values) * 1.15)
    ax.yaxis.grid(True, linestyle="--", alpha=0.45, zorder=0)
    ax.set_axisbelow(True)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.tight_layout()
    return fig, ax


def render_chart(chart_data: dict[str, Any], output_path: str | Path) -> str:
    """Render a validated bar chart payload as a PNG image and return its path."""
    target_path = _validate_output_path(output_path)
    fig, _ = _create_chart_figure(chart_data)

    try:
        target_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(
            target_path,
            format="png",
            dpi=150,
            bbox_inches="tight",
            pad_inches=0.2,
        )
    finally:
        plt.close(fig)

    return str(target_path)


def render_task_chart(
    task_record: dict[str, Any],
    output_dir: str | Path = "outputs/charts",
) -> dict[str, Any]:
    """Render task_record['chart_data'] to <output_dir>/<task_id>.png and return a copy."""
    if not isinstance(task_record, dict):
        raise ValueError(
            f"task_record must be a dict, got {type(task_record).__name__}."
        )

    if "task_id" not in task_record:
        raise ValueError("task_record must include 'task_id'.")
    if "chart_data" not in task_record:
        raise ValueError("task_record must include 'chart_data'.")

    task_id = _validate_non_empty_string(task_record["task_id"], "task_record['task_id']")
    if Path(task_id).name != task_id or task_id in {".", ".."}:
        raise ValueError(
            f"task_record['task_id'] must be a simple filename-safe identifier, got {task_id!r}."
        )

    base_dir = _validate_output_path(output_dir)
    saved_path = render_chart(task_record["chart_data"], base_dir / f"{task_id}.png")

    updated_record = dict(task_record)
    updated_record["image_path"] = saved_path
    return updated_record
