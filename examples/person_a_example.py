"""Reproducible Person A example using a fixed seed."""

from __future__ import annotations

import json
from pathlib import Path
import sys

SRC_DIR = Path(__file__).resolve().parent.parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from visual_task_factory import (
    TASK_TYPES,
    compute_gold_answer,
    create_task,
    generate_chart_data,
    generate_question,
)


def main() -> None:
    seed = 42
    category_count = 5

    chart_data = generate_chart_data(seed=seed, category_count=category_count)
    print("=== Generated Bar Chart Data (seed=42, category_count=5) ===")
    print(json.dumps(chart_data, indent=2))
    print()

    print("=== Generated Task Records (one per question type) ===")
    for task_type in TASK_TYPES:
        question = generate_question(
            chart_data=chart_data,
            task_type=task_type,
            seed=seed,
        )
        gold_answer = compute_gold_answer(
            chart_data=chart_data,
            task_type=task_type,
            question=question,
        )
        record = create_task(
            seed=seed,
            task_type=task_type,
            category_count=category_count,
        )
        assert record["question"] == question
        assert record["gold_answer"] == gold_answer
        print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
