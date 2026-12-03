"""Reproducible Person B example: render a seeded task chart to PNG."""

from __future__ import annotations

import json
from pathlib import Path
import sys

EXAMPLES_DIR = Path(__file__).resolve().parent
SRC_DIR = EXAMPLES_DIR.parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from visual_task_factory import create_task, render_task_chart


def main() -> None:
    task = create_task(seed=42, task_type="compare_two")
    output_dir = EXAMPLES_DIR / "sample_outputs"
    rendered_record = render_task_chart(task, output_dir=output_dir)

    print("=== Rendered Task Record (seed=42, task_type=compare_two) ===")
    print(json.dumps(rendered_record, indent=2))


if __name__ == "__main__":
    main()
