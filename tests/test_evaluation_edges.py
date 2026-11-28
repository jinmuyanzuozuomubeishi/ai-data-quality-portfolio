import pandas as pd

from quality_checker import (
    detect_invalid_decisions,
    detect_duplicate_samples,
    detect_decision_conflicts,
)


def test_decision_with_surrounding_whitespace():
    df = pd.DataFrame({
        "sample_id": ["A001"],
        "decision": [" 通过 "],
    })

    assert detect_invalid_decisions(df).tolist() == [True]


def test_decision_with_english_variant():
    df = pd.DataFrame({
        "sample_id": ["A001"],
        "decision": ["pass"],
    })

    assert detect_invalid_decisions(df).tolist() == [True]


def test_sample_ids_are_compared_literally():
    df = pd.DataFrame({
        "sample_id": [" A001 ", "A001"],
        "decision": ["通过", "退回"],
    })

    assert detect_duplicate_samples(df).tolist() == [False, False]
    assert detect_decision_conflicts(df).tolist() == [False, False]


def test_three_records_with_decision_conflict():
    df = pd.DataFrame({
        "sample_id": ["A001", "A001", "A001"],
        "decision": ["通过", "通过", "退回"],
    })

    assert detect_duplicate_samples(df).tolist() == [True, True, True]
    assert detect_decision_conflicts(df).tolist() == [True, True, True]


def test_three_records_without_decision_conflict():
    df = pd.DataFrame({
        "sample_id": ["A001", "A001", "A001"],
        "decision": ["通过", "通过", "通过"],
    })

    assert detect_duplicate_samples(df).tolist() == [True, True, True]
    assert detect_decision_conflicts(df).tolist() == [False, False, False]
