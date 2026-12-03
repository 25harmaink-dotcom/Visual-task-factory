"""Visual Task Factory package (Person A: data/questions; Person B: chart rendering)."""

from .renderer import render_chart, render_task_chart
from .task_generator import (
    EQUAL_COMPARISON_ANSWER,
    MAX_CATEGORIES,
    MIN_CATEGORIES,
    TASK_TYPES,
    compute_gold_answer,
    create_task,
    create_tasks_for_seed,
    generate_chart_data,
    generate_question,
    validate_chart_data,
)

__all__ = [
    "EQUAL_COMPARISON_ANSWER",
    "MAX_CATEGORIES",
    "MIN_CATEGORIES",
    "TASK_TYPES",
    "compute_gold_answer",
    "create_task",
    "create_tasks_for_seed",
    "generate_chart_data",
    "generate_question",
    "render_chart",
    "render_task_chart",
    "validate_chart_data",
]
