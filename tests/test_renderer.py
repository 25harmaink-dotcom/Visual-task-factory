"""Automated tests for Person B (bar-chart rendering)."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path

import matplotlib.pyplot as plt
import pytest

from visual_task_factory import (
    create_task,
    generate_chart_data,
    render_chart,
    render_task_chart,
)
from visual_task_factory.renderer import _create_chart_figure

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def test_valid_input_creates_non_empty_png_and_preserves_task_fields(
    tmp_path: Path,
) -> None:
    task = create_task(seed=42, task_type="compare_two", category_count=5)
    original_snapshot = deepcopy(task)

    rendered = render_task_chart(task, output_dir=tmp_path)

    assert task == original_snapshot
    assert rendered is not task
    expected_path = tmp_path / f"{task['task_id']}.png"
    assert rendered["image_path"] == str(expected_path)
    for key in ("task_id", "seed", "task_type", "chart_data", "question", "gold_answer"):
        assert rendered[key] == original_snapshot[key]

    assert expected_path.is_file()
    content = expected_path.read_bytes()
    assert len(content) > 0
    assert content.startswith(PNG_SIGNATURE)


def test_rendered_xaxis_displays_all_category_labels() -> None:
    chart_data = generate_chart_data(seed=7, category_count=5)
    fig, ax = _create_chart_figure(chart_data)
    try:
        fig.canvas.draw()
        rendered_labels = [tick.get_text() for tick in ax.get_xticklabels()]
        assert rendered_labels == chart_data["categories"]
    finally:
        plt.close(fig)


def test_rendered_bar_heights_match_values_in_order() -> None:
    chart_data = {
        "chart_type": "bar",
        "title": "Sample Bar Values",
        "x_label": "Category",
        "y_label": "Amount",
        "categories": ["Alpha", "Beta", "Gamma", "Delta"],
        "values": [42, 15.5, 99, 27],
    }
    fig, ax = _create_chart_figure(chart_data)
    try:
        heights = [patch.get_height() for patch in ax.patches]
        assert len(heights) == len(chart_data["values"])
        assert heights == pytest.approx(chart_data["values"])
    finally:
        plt.close(fig)


def test_axes_titles_and_labels_render_without_clipping_12_categories(
    tmp_path: Path,
) -> None:
    chart_data = generate_chart_data(seed=19, category_count=12)
    output_file = tmp_path / "twelve_categories.png"
    saved_path = render_chart(chart_data, output_file)
    assert Path(saved_path).is_file() and Path(saved_path).stat().st_size > 0

    fig, ax = _create_chart_figure(chart_data)
    try:
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
        fig_bbox = fig.bbox

        assert ax.get_title() == chart_data["title"]
        assert ax.get_xlabel() == chart_data["x_label"]
        assert ax.get_ylabel() == chart_data["y_label"]

        text_elements = [
            ax.title,
            ax.xaxis.label,
            ax.yaxis.label,
            *ax.get_xticklabels(),
            *ax.get_yticklabels(),
        ]
        for text_obj in text_elements:
            bbox = text_obj.get_window_extent(renderer=renderer)
            assert bbox.width > 0 and bbox.height > 0
            assert bbox.x0 >= fig_bbox.x0 - 1.0
            assert bbox.y0 >= fig_bbox.y0 - 1.0
            assert bbox.x1 <= fig_bbox.x1 + 1.0
            assert bbox.y1 <= fig_bbox.y1 + 1.0

        x_tick_boxes = [
            tick.get_window_extent(renderer=renderer)
            for tick in ax.get_xticklabels()
        ]
        for idx in range(len(x_tick_boxes) - 1):
            assert not x_tick_boxes[idx].overlaps(x_tick_boxes[idx + 1])
    finally:
        plt.close(fig)


@pytest.mark.parametrize(
    "bad_chart_data",
    [
        "not a dict",
        {},
        {
            "chart_type": "line",
            "title": "Sales",
            "x_label": "Item",
            "y_label": "Count",
            "categories": ["A", "B"],
            "values": [10, 20],
        },
        {
            "chart_type": "bar",
            "title": "",
            "x_label": "Item",
            "y_label": "Count",
            "categories": ["A", "B"],
            "values": [10, 20],
        },
        {
            "chart_type": "bar",
            "title": "Sales",
            "x_label": "  ",
            "y_label": "Count",
            "categories": ["A", "B"],
            "values": [10, 20],
        },
        {
            "chart_type": "bar",
            "title": "Sales",
            "x_label": "Item",
            "y_label": None,
            "categories": ["A", "B"],
            "values": [10, 20],
        },
        {
            "chart_type": "bar",
            "title": "Sales",
            "x_label": "Item",
            "y_label": "Count",
            "categories": ["OnlyOne"],
            "values": [10],
        },
        {
            "chart_type": "bar",
            "title": "Sales",
            "x_label": "Item",
            "y_label": "Count",
            "categories": [f"C{i}" for i in range(13)],
            "values": list(range(1, 14)),
        },
        {
            "chart_type": "bar",
            "title": "Sales",
            "x_label": "Item",
            "y_label": "Count",
            "categories": ["A", "A"],
            "values": [10, 20],
        },
        {
            "chart_type": "bar",
            "title": "Sales",
            "x_label": "Item",
            "y_label": "Count",
            "categories": ["A", "B"],
            "values": [10],
        },
        {
            "chart_type": "bar",
            "title": "Sales",
            "x_label": "Item",
            "y_label": "Count",
            "categories": ["A", "B"],
            "values": [10, 0],
        },
        {
            "chart_type": "bar",
            "title": "Sales",
            "x_label": "Item",
            "y_label": "Count",
            "categories": ["A", "B"],
            "values": [10, True],
        },
    ],
)
def test_invalid_or_missing_input_raises_value_error_without_creating_file(
    bad_chart_data: object,
    tmp_path: Path,
) -> None:
    target_path = tmp_path / "should_not_exist" / "bad_chart.png"

    with pytest.raises(ValueError):
        render_chart(bad_chart_data, target_path)  # type: ignore[arg-type]

    assert not target_path.exists()
