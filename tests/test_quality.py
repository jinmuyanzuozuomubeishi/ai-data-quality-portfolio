import pandas as pd
from quality_checker import (
    detect_invalid_decisions,
    detect_duplicate_samples,
    detect_decision_conflicts,
    detect_multiple_abnormalities,
    detect_missing_sample_ids
)


def test_invalid_decision():
    df = pd.DataFrame({
        "sample_id": ["a", "b", "c"],
        "decision": ["通过", "退回", "合格"]
    })

    invalid = detect_invalid_decisions(df)

    assert invalid.sum() == 1
    assert invalid.iloc[2]


def test_valid_decisions():
    df = pd.DataFrame({
        "sample_id": ["a", "b"],
        "decision": ["通过", "退回"]
    })

    valid_decisions = ["通过", "退回"]

    invalid = df[
        ~df["decision"].isin(valid_decisions)
    ]

    assert len(invalid) == 0


def test_duplicate_sample():
    df = pd.DataFrame({
        "sample_id": ["a", "b", "a"],
        "decision": ["通过", "退回", "通过"]
    })

    duplicate_mask = detect_duplicate_samples(df)

    assert duplicate_mask.sum() == 2
    assert duplicate_mask.iloc[0]
    assert not duplicate_mask.iloc[1]
    assert duplicate_mask.iloc[2]


def test_decision_conflict():
    df = pd.DataFrame({
        "sample_id": ["a", "b", "a"],
        "decision": ["通过", "退回", "退回"]
    })

    conflict_mask = detect_decision_conflicts(df)

    assert conflict_mask.sum() == 2
    assert conflict_mask.iloc[0]
    assert not conflict_mask.iloc[1]
    assert conflict_mask.iloc[2]


def test_empty_dataframe():
    df = pd.DataFrame({
        "sample_id": [],
        "decision": []
    })

    assert len(df) == 0
    assert df["sample_id"].isna().sum() == 0
    assert df["decision"].isin(["通过", "退回"]).sum() == 0


def test_multiple_abnormalities():
    df = pd.DataFrame({
        "sample_id": ["a", "a"],
        "decision": ["通过", "合格"]
    })

    abnormal_mask = detect_multiple_abnormalities(df)

    assert abnormal_mask.sum() == 1
    assert not abnormal_mask.iloc[0]
    assert abnormal_mask.iloc[1]


def test_duplicate_samples_empty_dataframe():
    df = pd.DataFrame({
        "sample_id": [],
        "decision": []
    })

    duplicate_mask = detect_duplicate_samples(df)

    assert len(duplicate_mask) == 0
    assert duplicate_mask.sum() == 0


def test_decision_conflict_without_duplicates():
    df = pd.DataFrame({
        "sample_id": ["a", "b", "c"],
        "decision": ["通过", "退回", "通过"]
    })

    conflict_mask = detect_decision_conflicts(df)

    assert conflict_mask.sum() == 0
    assert not conflict_mask.any()


def test_duplicate_sample_without_conflict():
    df = pd.DataFrame({
        "sample_id": ["a", "a", "b"],
        "decision": ["通过", "通过", "退回"]
    })

    conflict_mask = detect_decision_conflicts(df)

    assert conflict_mask.sum() == 0
    assert not conflict_mask.any()


def test_missing_sample_ids():
    df = pd.DataFrame({
        "sample_id": ["a", None, "c"],
        "decision": ["通过", "退回", "通过"]
    })

    missing_mask = detect_missing_sample_ids(df)

    assert missing_mask.sum() == 1
    assert not missing_mask.iloc[0]
    assert missing_mask.iloc[1]
    assert not missing_mask.iloc[2]


def test_all_sample_ids_missing():
    df = pd.DataFrame({
        "sample_id": [None, None, None],
        "decision": ["通过", "退回", "通过"]
    })

    missing_mask = detect_missing_sample_ids(df)

    assert missing_mask.sum() == 3
    assert missing_mask.all()


def test_partially_missing_sample_ids():
    df = pd.DataFrame({
        "sample_id": ["a", None, "c", None],
        "decision": ["通过", "退回", "通过", "退回"]
    })

    missing_mask = detect_missing_sample_ids(df)

    assert missing_mask.sum() == 2
    assert missing_mask.tolist() == [False, True, False, True]


def test_missing_id_with_invalid_decision():
    df = pd.DataFrame({
        "sample_id": [None, "a"],
        "decision": ["合格", "通过"]
    })

    missing_mask = detect_missing_sample_ids(df)
    invalid_mask = detect_invalid_decisions(df)

    assert missing_mask.sum() == 1
    assert invalid_mask.sum() == 1
    assert (missing_mask & invalid_mask).sum() == 1


def test_missing_sample_ids_empty_dataframe():
    df = pd.DataFrame({
        "sample_id": [],
        "decision": []
    })

    missing_mask = detect_missing_sample_ids(df)

    assert len(missing_mask) == 0
    assert missing_mask.sum() == 0


def test_missing_id_with_conflict():
    df = pd.DataFrame({
        "sample_id": [None, None, "a"],
        "decision": ["通过", "退回", "通过"]
    })

    missing_mask = detect_missing_sample_ids(df)
    conflict_mask = detect_decision_conflicts(df)

    assert missing_mask.sum() == 2
    assert conflict_mask.sum() == 0
    assert not conflict_mask.any()
    assert (missing_mask & conflict_mask).sum() == 0


def test_missing_decision_is_invalid():
    df = pd.DataFrame({
        "sample_id": ["a", "b", "c"],
        "decision": ["通过", None, "退回"]
    })

    invalid_mask = detect_invalid_decisions(df)

    assert invalid_mask.sum() == 1
    assert not invalid_mask.iloc[0]
    assert invalid_mask.iloc[1]
    assert not invalid_mask.iloc[2]


def test_nan_decision_is_invalid():
    df = pd.DataFrame({
        "sample_id": ["a", "b", "c"],
        "decision": ["通过", float("nan"), "退回"]
    })

    invalid_mask = detect_invalid_decisions(df)

    assert invalid_mask.sum() == 1
    assert invalid_mask.iloc[1]



def test_decision_with_whitespace_is_invalid():
    df = pd.DataFrame({
        "sample_id": ["a", "b"],
        "decision": [" 通过 ", "退回"]
    })

    invalid_mask = detect_invalid_decisions(df)

    assert invalid_mask.sum() == 1
    assert invalid_mask.iloc[0]
    assert not invalid_mask.iloc[1]


def test_decision_with_tab_is_invalid():
    df = pd.DataFrame({
        "sample_id": ["a", "b"],
        "decision": ["\t通过", "退回"]
    })

    invalid_mask = detect_invalid_decisions(df)

    assert invalid_mask.sum() == 1
    assert invalid_mask.iloc[0]


def test_decision_with_newline_is_invalid():
    df = pd.DataFrame({
        "sample_id": ["a", "b"],
        "decision": ["通过\\n", "退回"]
    })

    invalid_mask = detect_invalid_decisions(df)

    assert invalid_mask.sum() == 1
    assert invalid_mask.iloc[0]
    assert not invalid_mask.iloc[1]


def test_decision_with_different_case_is_invalid():
    df = pd.DataFrame({
        "sample_id": ["a", "b"],
        "decision": ["pass", "通过"]
    })

    invalid_mask = detect_invalid_decisions(df)

    assert invalid_mask.sum() == 1
    assert invalid_mask.iloc[0]
    assert not invalid_mask.iloc[1]



def test_empty_string_decision_is_invalid():
    df = pd.DataFrame({
        "sample_id": ["a", "b"],
        "decision": ["", "通过"]
    })

    invalid_mask = detect_invalid_decisions(df)

    assert invalid_mask.sum() == 1
    assert invalid_mask.iloc[0]
    assert not invalid_mask.iloc[1]


def test_numeric_decision_is_invalid():
    df = pd.DataFrame({
        "sample_id": ["a", "b"],
        "decision": [1, "通过"]
    })

    invalid_mask = detect_invalid_decisions(df)

    assert invalid_mask.sum() == 1
    assert invalid_mask.iloc[0]
    assert not invalid_mask.iloc[1]


def test_boolean_decision_is_invalid():
    df = pd.DataFrame({
        "sample_id": ["a", "b"],
        "decision": [True, "通过"]
    })

    invalid_mask = detect_invalid_decisions(df)

    assert invalid_mask.sum() == 1
    assert invalid_mask.iloc[0]
    assert not invalid_mask.iloc[1]
