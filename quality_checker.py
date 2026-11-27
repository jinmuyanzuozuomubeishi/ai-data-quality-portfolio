def detect_invalid_decisions(df):
    valid_decisions = ["通过", "退回"]
    return ~df["decision"].isin(valid_decisions)


def detect_duplicate_samples(df):
    return df["sample_id"].duplicated()


def detect_decision_conflicts(df):
    conflicts = (
        df.groupby("sample_id", dropna=False)["decision"]
        .nunique()
    )

    conflict_ids = conflicts[conflicts > 1].index

    return df["sample_id"].isin(conflict_ids)


def detect_multiple_abnormalities(df):
    is_invalid = detect_invalid_decisions(df)
    has_conflict = detect_decision_conflicts(df)

    return is_invalid & has_conflict


def detect_missing_sample_ids(df):
    return df["sample_id"].isna()
