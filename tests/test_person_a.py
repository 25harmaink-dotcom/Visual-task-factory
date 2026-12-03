"""Automated tests for Person A (seeded data, questions, gold answers)."""

from __future__ import annotations

import pytest

from visual_task_factory import (
    EQUAL_COMPARISON_ANSWER,
    MAX_CATEGORIES,
    MIN_CATEGORIES,
    TASK_TYPES,
    compute_gold_answer,
    create_task,
    create_tasks_for_seed,
    generate_chart_data,
    generate_question,
)

PERSON_A_FIELDS = {
    "task_id",
    "seed",
    "task_type",
    "chart_data",
    "question",
    "gold_answer",
}
OTHER_OWNER_FIELDS = {
    "image_path",
    "model_id",
    "raw_model_answer",
    "score",
    "status",
}


def test_same_seed_reproduces_identical_data_and_tasks() -> None:
    first_data = generate_chart_data(seed=42, category_count=5)
    second_data = generate_chart_data(seed=42, category_count=5)
    assert first_data == second_data

    first_tasks = create_tasks_for_seed(seed=42, category_count=5)
    second_tasks = create_tasks_for_seed(seed=42, category_count=5)
    assert first_tasks == second_tasks


def test_different_seeds_normally_produce_different_datasets() -> None:
    dataset_a = generate_chart_data(seed=10, category_count=5)
    dataset_b = generate_chart_data(seed=11, category_count=5)
    assert dataset_a != dataset_b


def test_generated_data_and_task_fields_are_valid() -> None:
    tasks = create_tasks_for_seed(seed=0, category_count=6)
    assert [task["task_type"] for task in tasks] == list(TASK_TYPES)

    for task in tasks:
        assert set(task.keys()) == PERSON_A_FIELDS
        assert PERSON_A_FIELDS.isdisjoint(OTHER_OWNER_FIELDS)
        assert task["seed"] == 0
        assert isinstance(task["task_id"], str) and task["task_id"]
        assert isinstance(task["question"], str) and task["question"]
        assert isinstance(task["gold_answer"], str) and task["gold_answer"]

        chart_data = task["chart_data"]
        assert chart_data["chart_type"] == "bar"
        categories = chart_data["categories"]
        values = chart_data["values"]
        assert len(categories) == 6
        assert len(values) == 6
        assert len(set(categories)) == 6
        assert all(isinstance(cat, str) and cat.strip() for cat in categories)
        assert all(
            isinstance(val, (int, float)) and not isinstance(val, bool) and val > 0
            for val in values
        )


@pytest.mark.parametrize("bad_seed", [-1, True, False, 1.5, "42", None])
def test_invalid_seed_raises_error(bad_seed: object) -> None:
    with pytest.raises((TypeError, ValueError)):
        generate_chart_data(seed=bad_seed)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "bad_count",
    [0, 1, -3, MAX_CATEGORIES + 1, True, "5", 4.2, None],
)
def test_invalid_category_count_raises_error(bad_count: object) -> None:
    with pytest.raises((TypeError, ValueError)):
        generate_chart_data(seed=42, category_count=bad_count)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad_type", ["", "average", "median", 123, None])
def test_invalid_task_type_raises_error(bad_type: object) -> None:
    with pytest.raises(ValueError):
        create_task(seed=42, task_type=bad_type)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "bad_chart_data",
    [
        "not a dict",
        {},
        {"categories": ["A"], "values": [10]},
        {"categories": ["A", "B"], "values": [10]},
        {"categories": ["A", "A"], "values": [10, 20]},
        {"categories": ["A", "  "], "values": [10, 20]},
        {"categories": ["A", "B"], "values": [10, 0]},
        {"categories": ["A", "B"], "values": [10, -5]},
        {"categories": ["A", "B"], "values": [10, True]},
        {"categories": ["A", "B"], "values": [10, float("nan")]},
    ],
)
def test_invalid_chart_data_raises_error(bad_chart_data: object) -> None:
    with pytest.raises((TypeError, ValueError)):
        generate_question(
            chart_data=bad_chart_data,  # type: ignore[arg-type]
            task_type="highest_or_lowest",
            seed=42,
        )


def test_unknown_category_or_bad_question_raises_error() -> None:
    chart_data = {
        "chart_type": "bar",
        "categories": ["Apples", "Bananas", "Cherries"],
        "values": [15, 30, 25],
    }

    with pytest.raises(ValueError, match="unknown category"):
        compute_gold_answer(
            chart_data,
            "category_value",
            "What is the value for Mangoes?",
        )

    with pytest.raises(ValueError):
        compute_gold_answer(
            chart_data,
            "compare_two",
            "Which category has the higher value: Apples or Mangoes?",
        )

    with pytest.raises(ValueError):
        compute_gold_answer(
            chart_data,
            "compare_two",
            "Which category has the higher value: Apples or Apples?",
        )

    with pytest.raises(ValueError):
        compute_gold_answer(
            chart_data,
            "highest_or_lowest",
            "What is the average value?",
        )


def test_all_three_question_types_and_valid_category_references() -> None:
    for seed in range(1, 15):
        for count in (MIN_CATEGORIES, 5, MAX_CATEGORIES):
            chart_data = generate_chart_data(seed=seed, category_count=count)
            categories = chart_data["categories"]
            values = chart_data["values"]
            by_cat = dict(zip(categories, values))

            # 1. highest_or_lowest
            t_extrema = create_task(seed=seed, task_type="highest_or_lowest", category_count=count)
            assert t_extrema["gold_answer"] in categories
            if "highest" in t_extrema["question"]:
                assert by_cat[t_extrema["gold_answer"]] == max(values)
            else:
                assert "lowest" in t_extrema["question"]
                assert by_cat[t_extrema["gold_answer"]] == min(values)

            # 2. category_value
            t_lookup = create_task(seed=seed, task_type="category_value", category_count=count)
            prefix = "What is the value for "
            assert t_lookup["question"].startswith(prefix)
            assert t_lookup["question"].endswith("?")
            named_cat = t_lookup["question"][len(prefix) : -1]
            assert named_cat in by_cat
            assert t_lookup["gold_answer"] == str(by_cat[named_cat])

            # 3. compare_two
            t_compare = create_task(seed=seed, task_type="compare_two", category_count=count)
            assert t_compare["question"].startswith("Which category has the ")
            pair_part = t_compare["question"].split(": ", maxsplit=1)[1][:-1]
            cat_a, cat_b = pair_part.split(" or ")
            assert cat_a in by_cat and cat_b in by_cat
            assert cat_a != cat_b
            if by_cat[cat_a] == by_cat[cat_b]:
                assert t_compare["gold_answer"] == EQUAL_COMPARISON_ANSWER
            elif "higher" in t_compare["question"]:
                expected = cat_a if by_cat[cat_a] > by_cat[cat_b] else cat_b
                assert t_compare["gold_answer"] == expected
            else:
                expected = cat_a if by_cat[cat_a] < by_cat[cat_b] else cat_b
                assert t_compare["gold_answer"] == expected


def test_ties_follow_first_in_order_and_equal_comparison_rules() -> None:
    chart_data = {
        "chart_type": "bar",
        "categories": ["Alpha", "Beta", "Gamma", "Delta"],
        "values": [80, 20, 80, 20],
    }

    assert (
        compute_gold_answer(
            chart_data,
            "highest_or_lowest",
            "Which category has the highest value?",
        )
        == "Alpha"
    )
    assert (
        compute_gold_answer(
            chart_data,
            "highest_or_lowest",
            "Which category has the lowest value?",
        )
        == "Beta"
    )
    assert (
        compute_gold_answer(
            chart_data,
            "compare_two",
            "Which category has the higher value: Alpha or Gamma?",
        )
        == EQUAL_COMPARISON_ANSWER
    )
    assert (
        compute_gold_answer(
            chart_data,
            "compare_two",
            "Which category has the lower value: Beta or Delta?",
        )
        == EQUAL_COMPARISON_ANSWER
    )
    assert (
        compute_gold_answer(
            chart_data,
            "compare_two",
            "Which category has the higher value: Beta or Gamma?",
        )
        == "Gamma"
    )
    assert (
        compute_gold_answer(
            chart_data,
            "compare_two",
            "Which category has the lower value: Alpha or Delta?",
        )
        == "Delta"
    )
