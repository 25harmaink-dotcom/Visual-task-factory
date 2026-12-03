# Visual Task Factory — Person A Component

Person A generates deterministic synthetic bar-chart datasets, creates questions from those datasets, and computes exact `gold_answer` values using Python code (with no AI calls or external dependencies).

## First-Version Scope & Ownership

- **Person A (implemented here):** Seeded bar-chart data, question generation, and `gold_answer` calculation (`task_id`, `seed`, `task_type`, `chart_data`, `question`, `gold_answer`).
- **Person B (not implemented here):** Render `chart_data` as a bar-chart image and set `image_path`.
- **Person C (not implemented here):** Send `image_path` and `question` to one vision model and set `model_id` and `raw_model_answer`.
- **Person D (not implemented here):** Score `raw_model_answer` against `gold_answer` and set `score` and `status`.

## Quick Start

Run the automated tests (no API keys or network required):

```bash
python3 -m pytest
```

Run the reproducible example (uses fixed `seed=42`):

```bash
python3 examples/person_a_example.py
```

## Public API (`visual_task_factory`)

- `generate_chart_data(seed, category_count=5)` — Generates reproducible bar-chart data (`seed >= 0`, `2 <= category_count <= 12`).
- `generate_question(chart_data, task_type, seed)` — Generates one question referencing only categories present in `chart_data`.
- `compute_gold_answer(chart_data, task_type, question)` — Computes the exact `gold_answer` from `chart_data`.
- `create_task(seed, task_type, category_count=5)` — Returns one task record with Person A's 6 fields.
- `create_tasks_for_seed(seed, category_count=5)` — Returns 3 task records (one per question type) sharing the same seeded dataset.

## Shared Task Record Fields

Person A returns a dictionary with **only** these 6 fields:

| Field | Type | Description |
| --- | --- | --- |
| `task_id` | `str` | Deterministic ID formatted as `task-<seed>-n<category_count>-<task_type>` |
| `seed` | `int` | Non-negative integer seed (`>= 0`) used to generate the dataset and question |
| `task_type` | `str` | One of `"highest_or_lowest"`, `"category_value"`, `"compare_two"` |
| `chart_data` | `dict` | Bar-chart payload (see format below) |
| `question` | `str` | Question text derived from `chart_data` |
| `gold_answer` | `str` | Ground-truth answer calculated in code from `chart_data` |

Downstream owners populate `image_path` (Person B), `model_id` and `raw_model_answer` (Person C), and `score` and `status` (Person D).

## `chart_data` Format (for Person B)

```json
{
  "chart_type": "bar",
  "title": "Fruit Sales",
  "x_label": "Fruit",
  "y_label": "Units Sold",
  "categories": ["Kiwis", "Bananas", "Grapes", "Apples", "Oranges"],
  "values": [41, 25, 83, 52, 67]
}
```

- `chart_type`: Always `"bar"`.
- `title`, `x_label`, `y_label`: Human-readable chart title and axis labels (`str`).
- `categories`: Ordered list of unique non-empty category names (`list[str]`, length 2–12).
- `values`: Ordered list of positive integers (`list[int]`, range `10`–`100`, matching `categories` by index).

## Question Types & `gold_answer` Formats (for Person D)

Every `gold_answer` is returned as a `str`:

1. **`"highest_or_lowest"`**
   - Question: `"Which category has the highest value?"` or `"Which category has the lowest value?"`
   - `gold_answer`: Exact winning category name (e.g., `"Grapes"`).
   - **Tie rule:** If multiple categories tie for highest or lowest, the **first** matching category in `chart_data["categories"]` order is chosen.

2. **`"category_value"`**
   - Question: `"What is the value for <category>?"`
   - `gold_answer`: String representation of that category's numeric value (e.g., `"83"`).

3. **`"compare_two"`**
   - Question: `"Which category has the higher value: <cat_a> or <cat_b>?"` or `"Which category has the lower value: <cat_a> or <cat_b>?"`
   - `gold_answer`: Exact winning category name (e.g., `"Oranges"`), or `"They are equal"` if both categories have the exact same value.

## Seed Behavior

- Seeds are non-negative integers (`0`, `1`, `2`, ...).
- The same `(seed, category_count, task_type)` always produces the exact same `chart_data`, `question`, and `gold_answer` across Python runs.
- Using the same `seed` and `category_count` across the 3 task types shares the same `chart_data` so multiple questions can reference the same rendered chart.
- Different seeds normally produce different datasets.
- **Privacy reminder for Person C:** Never send `chart_data` or `gold_answer` to the vision model—send only the rendered image (`image_path`) and `question`.
