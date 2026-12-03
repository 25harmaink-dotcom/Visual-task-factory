"""Person A component: seeded bar-chart data, questions, and gold answers."""

from __future__ import annotations

import hashlib
import math
import random
import re
from typing import Any

TASK_TYPES: tuple[str, ...] = (
    "highest_or_lowest",
    "category_value",
    "compare_two",
)

MIN_CATEGORIES = 2
MAX_CATEGORIES = 12
MIN_VALUE = 10
MAX_VALUE = 100
EQUAL_COMPARISON_ANSWER = "They are equal"

_THEMES: tuple[dict[str, Any], ...] = (
    {
        "title": "Fruit Sales",
        "x_label": "Fruit",
        "y_label": "Units Sold",
        "categories": (
            "Apples",
            "Bananas",
            "Cherries",
            "Dates",
            "Figs",
            "Grapes",
            "Kiwis",
            "Lemons",
            "Mangoes",
            "Oranges",
            "Peaches",
            "Pears",
        ),
    },
    {
        "title": "Bookstore Inventory",
        "x_label": "Genre",
        "y_label": "Books in Stock",
        "categories": (
            "Action",
            "Art",
            "Comics",
            "Drama",
            "Fantasy",
            "History",
            "Horror",
            "Mystery",
            "Poetry",
            "Science",
            "Travel",
            "Trivia",
        ),
    },
    {
        "title": "Daily Cafe Orders",
        "x_label": "Drink",
        "y_label": "Orders",
        "categories": (
            "Americano",
            "Chai",
            "Cider",
            "Cocoa",
            "Espresso",
            "Latte",
            "Lemonade",
            "Matcha",
            "Milkshake",
            "Mocha",
            "Smoothie",
            "Tea",
        ),
    },
    {
        "title": "Sports Club Members",
        "x_label": "Sport",
        "y_label": "Members",
        "categories": (
            "Archery",
            "Boxing",
            "Cycling",
            "Fencing",
            "Golf",
            "Hockey",
            "Rowing",
            "Running",
            "Skiing",
            "Soccer",
            "Surfing",
            "Tennis",
        ),
    },
    {
        "title": "Office Supplies",
        "x_label": "Item",
        "y_label": "Quantity",
        "categories": (
            "Binders",
            "Clips",
            "Crayons",
            "Erasers",
            "Folders",
            "Glue",
            "Markers",
            "Notebooks",
            "Pencils",
            "Pens",
            "Rulers",
            "Staplers",
        ),
    },
)

_HIGHEST_LOWEST_RE = re.compile(
    r"^Which category has the (highest|lowest) value\?$"
)
_CATEGORY_VALUE_RE = re.compile(r"^What is the value for (.+)\?$")
_COMPARE_TWO_RE = re.compile(
    r"^Which category has the (higher|lower) value: (.+)\?$"
)


def _validate_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an integer, got {type(value).__name__}.")
    return value


def _validate_seed(seed: Any) -> int:
    seed_int = _validate_int(seed, "seed")
    if seed_int < 0:
        raise ValueError(f"seed must be non-negative (>= 0), got {seed_int}.")
    return seed_int


def _validate_category_count(category_count: Any) -> int:
    count = _validate_int(category_count, "category_count")
    if count < MIN_CATEGORIES or count > MAX_CATEGORIES:
        raise ValueError(
            f"category_count must be between {MIN_CATEGORIES} and {MAX_CATEGORIES}, "
            f"got {count}."
        )
    return count


def _validate_task_type(task_type: Any) -> str:
    if not isinstance(task_type, str) or task_type not in TASK_TYPES:
        allowed = ", ".join(TASK_TYPES)
        raise ValueError(
            f"task_type must be one of ({allowed}), got {task_type!r}."
        )
    return task_type


def validate_chart_data(chart_data: Any) -> tuple[list[str], list[int | float]]:
    """Validate chart_data structure and return (categories, values)."""
    if not isinstance(chart_data, dict):
        raise TypeError(
            f"chart_data must be a dict, got {type(chart_data).__name__}."
        )
    if "categories" not in chart_data or "values" not in chart_data:
        raise ValueError("chart_data must include 'categories' and 'values' keys.")

    raw_categories = chart_data["categories"]
    raw_values = chart_data["values"]

    if not isinstance(raw_categories, list) or not isinstance(raw_values, list):
        raise TypeError("chart_data 'categories' and 'values' must be lists.")
    if len(raw_categories) != len(raw_values):
        raise ValueError(
            "chart_data 'categories' and 'values' must have the same length "
            f"({len(raw_categories)} != {len(raw_values)})."
        )
    if len(raw_categories) < MIN_CATEGORIES:
        raise ValueError(
            f"chart_data must have at least {MIN_CATEGORIES} categories, "
            f"got {len(raw_categories)}."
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
            raise TypeError(
                f"Value at index {index} must be a number, got {type(val).__name__}."
            )
        if not math.isfinite(val) or val <= 0:
            raise ValueError(
                f"Value at index {index} must be a finite positive number (> 0), "
                f"got {val!r}."
            )
        values.append(val)

    return categories, values


def _derive_rng(seed: int, *parts: object) -> random.Random:
    """Create a cross-process deterministic RNG from seed and context parts."""
    payload = ":".join([str(seed), *(str(part) for part in parts)]).encode("utf-8")
    digest = hashlib.sha256(payload).digest()
    return random.Random(int.from_bytes(digest, "big"))


def generate_chart_data(seed: int, category_count: int = 5) -> dict[str, Any]:
    """Generate deterministic synthetic bar-chart data from a seed."""
    valid_seed = _validate_seed(seed)
    valid_count = _validate_category_count(category_count)

    rng = _derive_rng(valid_seed, "chart_data", valid_count)
    theme = rng.choice(_THEMES)
    categories = rng.sample(theme["categories"], valid_count)
    values = [rng.randint(MIN_VALUE, MAX_VALUE) for _ in range(valid_count)]

    return {
        "chart_type": "bar",
        "title": theme["title"],
        "x_label": theme["x_label"],
        "y_label": theme["y_label"],
        "categories": categories,
        "values": values,
    }


def generate_question(
    chart_data: dict[str, Any],
    task_type: str,
    seed: int,
) -> str:
    """Generate one deterministic question for chart_data and task_type."""
    categories, _ = validate_chart_data(chart_data)
    valid_type = _validate_task_type(task_type)
    valid_seed = _validate_seed(seed)

    rng = _derive_rng(valid_seed, "question", valid_type, *categories)

    if valid_type == "highest_or_lowest":
        direction = rng.choice(("highest", "lowest"))
        return f"Which category has the {direction} value?"

    if valid_type == "category_value":
        category = rng.choice(categories)
        return f"What is the value for {category}?"

    cat_a, cat_b = rng.sample(categories, 2)
    direction = rng.choice(("higher", "lower"))
    return f"Which category has the {direction} value: {cat_a} or {cat_b}?"


def _format_number(value: int | float) -> str:
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def _parse_comparison_pair(
    pair_text: str,
    categories: list[str],
) -> tuple[str, str]:
    category_set = set(categories)
    matches: list[tuple[str, str]] = []
    delimiter = " or "
    start = 0
    while True:
        idx = pair_text.find(delimiter, start)
        if idx == -1:
            break
        left = pair_text[:idx]
        right = pair_text[idx + len(delimiter) :]
        if left in category_set and right in category_set:
            matches.append((left, right))
        start = idx + 1

    if len(matches) != 1:
        raise ValueError(
            "Comparison question must reference two valid categories from chart_data: "
            f"{pair_text!r}."
        )
    cat_a, cat_b = matches[0]
    if cat_a == cat_b:
        raise ValueError(
            f"Comparison question must compare two distinct categories, got {cat_a!r}."
        )
    return cat_a, cat_b


def compute_gold_answer(
    chart_data: dict[str, Any],
    task_type: str,
    question: str,
) -> str:
    """Compute the deterministic gold_answer directly from chart_data."""
    categories, values = validate_chart_data(chart_data)
    valid_type = _validate_task_type(task_type)

    if not isinstance(question, str) or not question.strip():
        raise ValueError("question must be a non-empty string.")

    value_by_category = dict(zip(categories, values))

    if valid_type == "highest_or_lowest":
        match = _HIGHEST_LOWEST_RE.match(question)
        if match is None:
            raise ValueError(
                f"Invalid highest_or_lowest question format: {question!r}."
            )
        direction = match.group(1)
        target_value = max(values) if direction == "highest" else min(values)
        # Iterate in original order so ties always pick the first matching category.
        for category, value in zip(categories, values):
            if value == target_value:
                return category

    if valid_type == "category_value":
        match = _CATEGORY_VALUE_RE.match(question)
        if match is None:
            raise ValueError(
                f"Invalid category_value question format: {question!r}."
            )
        category = match.group(1)
        if category not in value_by_category:
            raise ValueError(
                f"Question references unknown category {category!r}."
            )
        return _format_number(value_by_category[category])

    match = _COMPARE_TWO_RE.match(question)
    if match is None:
        raise ValueError(f"Invalid compare_two question format: {question!r}.")
    direction, pair_text = match.group(1), match.group(2)
    cat_a, cat_b = _parse_comparison_pair(pair_text, categories)

    val_a = value_by_category[cat_a]
    val_b = value_by_category[cat_b]
    if val_a == val_b:
        return EQUAL_COMPARISON_ANSWER
    if direction == "higher":
        return cat_a if val_a > val_b else cat_b
    return cat_a if val_a < val_b else cat_b


def create_task(
    seed: int,
    task_type: str,
    category_count: int = 5,
) -> dict[str, Any]:
    """Build a Person A task record containing only Person A's owned fields."""
    valid_seed = _validate_seed(seed)
    valid_type = _validate_task_type(task_type)
    valid_count = _validate_category_count(category_count)

    chart_data = generate_chart_data(seed=valid_seed, category_count=valid_count)
    question = generate_question(
        chart_data=chart_data,
        task_type=valid_type,
        seed=valid_seed,
    )
    gold_answer = compute_gold_answer(
        chart_data=chart_data,
        task_type=valid_type,
        question=question,
    )

    return {
        "task_id": f"task-{valid_seed}-n{valid_count}-{valid_type}",
        "seed": valid_seed,
        "task_type": valid_type,
        "chart_data": chart_data,
        "question": question,
        "gold_answer": gold_answer,
    }


def create_tasks_for_seed(
    seed: int,
    category_count: int = 5,
) -> list[dict[str, Any]]:
    """Create one task of each supported task_type from the same seeded dataset."""
    return [
        create_task(seed=seed, task_type=task_type, category_count=category_count)
        for task_type in TASK_TYPES
    ]
