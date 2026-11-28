"""Synthetic contract tests for the future Bank Marketing checker."""

import csv
from io import StringIO

import pytest

from bank_quality_checker import run_bank_quality_checks


EXPECTED_COLUMNS = [
    "age", "job", "marital", "education", "default", "balance",
    "housing", "loan", "contact", "day", "month", "duration",
    "campaign", "pdays", "previous", "poutcome", "y",
]


def make_row(**overrides):
    row = {
        "age": "35", "job": "admin.", "marital": "married",
        "education": "secondary", "default": "no", "balance": "100",
        "housing": "yes", "loan": "no", "contact": "cellular",
        "day": "15", "month": "may", "duration": "60",
        "campaign": "1", "pdays": "-1", "previous": "0",
        "poutcome": "unknown", "y": "no",
    }
    row.update(overrides)
    return row


def make_csv(rows, columns=None):
    if columns is None:
        columns = EXPECTED_COLUMNS
    output = StringIO()
    writer = csv.writer(output, delimiter=";", lineterminator="\n")
    writer.writerow(columns)
    for row in rows:
        if isinstance(row, dict):
            writer.writerow([row.get(column, "") for column in columns])
        else:
            writer.writerow(row)
    return output.getvalue()


def run_small(csv_text):
    result = run_bank_quality_checks(csv_text)
    snapshot_issues = [
        issue for issue in result["issues"]
        if issue["rule_id"] == "B1"
        and issue["error_type"] == "snapshot_record_count_mismatch"
    ]
    assert len(snapshot_issues) == 1
    return result


def rule_issues(result, rule_id):
    return [issue for issue in result["issues"] if issue["rule_id"] == rule_id]


def error_types(result, rule_id):
    return {issue["error_type"] for issue in rule_issues(result, rule_id)}


def test_t01_valid_schema_only_reports_snapshot_size_difference():
    result = run_small(make_csv([make_row()]))
    assert error_types(result, "B1") == {"snapshot_record_count_mismatch"}
    assert result["summary"]["B1"]["issue_count"] == 1


def test_t02_missing_column_reports_missing_column_and_row_width():
    columns = [column for column in EXPECTED_COLUMNS if column != "loan"]
    result = run_small(make_csv([make_row()], columns))
    assert "missing_column" in error_types(result, "B1")
    assert "row_width_mismatch" not in error_types(result, "B1")


def test_t03_extra_header_with_short_raw_row_reports_width_and_parsed_null():
    columns = EXPECTED_COLUMNS + ["extra"]
    row = [make_row()[column] for column in EXPECTED_COLUMNS]
    result = run_small(make_csv([row], columns))
    assert {"extra_column", "row_width_mismatch"} <= error_types(result, "B1")
    assert any(issue["column"] == "extra" and issue["error_type"] == "parsed_null" for issue in rule_issues(result, "B2"))


def test_t04_duplicate_header_reports_duplicate_and_missing_column():
    columns = EXPECTED_COLUMNS.copy()
    columns[1] = "age"
    row = [make_row()[column] for column in EXPECTED_COLUMNS]
    result = run_small(make_csv([row], columns))
    assert {"duplicate_column", "missing_column"} <= error_types(result, "B1")


def test_t05_swapped_columns_reports_order_mismatch():
    columns = EXPECTED_COLUMNS.copy()
    first, second = columns.index("day"), columns.index("month")
    columns[first], columns[second] = columns[second], columns[first]
    row = [make_row()[column] for column in columns]
    result = run_small(make_csv([row], columns))
    assert "column_order_mismatch" in error_types(result, "B1")


def test_t06_empty_raw_cell_is_reported_as_missing():
    result = run_small(make_csv([make_row(balance="")]))
    issues = rule_issues(result, "B2")
    assert any(issue["error_type"] == "raw_empty_cell" and issue["column"] == "balance" for issue in issues)


def test_t07_literal_nan_is_reported_as_parsed_null():
    result = run_small(make_csv([make_row(balance="NaN")]))
    issues = rule_issues(result, "B2")
    assert any(issue["error_type"] == "parsed_null" and issue["column"] == "balance" for issue in issues)


def test_t08_whitespace_only_cell_is_candidate_and_not_trimmed():
    result = run_small(make_csv([make_row(job="   ")]))
    issues = rule_issues(result, "B2")
    assert any(issue["error_type"] == "whitespace_only_candidate" and issue["column"] == "job" for issue in issues)


def test_t09_unknown_is_not_a_missing_value():
    result = run_small(make_csv([make_row(job="unknown")]))
    assert rule_issues(result, "B2") == []


def test_t10_empty_cell_is_missing_but_contact_unknown_is_not():
    result = run_small(make_csv([make_row(balance="", contact="unknown")]))
    issues = rule_issues(result, "B2")
    assert {(issue["column"], issue["error_type"]) for issue in issues} == {("balance", "raw_empty_cell")}


def test_t11_all_bank_full_candidate_categories_are_accepted():
    domains = {
        "job": ["admin.", "blue-collar", "entrepreneur", "housemaid", "management", "retired", "self-employed", "services", "student", "technician", "unemployed", "unknown"],
        "marital": ["divorced", "married", "single"],
        "education": ["primary", "secondary", "tertiary", "unknown"],
        "default": ["yes", "no"], "housing": ["yes", "no"],
        "loan": ["yes", "no"],
        "contact": ["cellular", "telephone", "unknown"],
        "month": ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"],
        "poutcome": ["unknown", "other", "failure", "success"],
        "y": ["yes", "no"],
    }
    rows = [make_row(**{column: value}) for column, values in domains.items() for value in values]
    result = run_small(make_csv(rows))
    assert rule_issues(result, "B3") == []


def test_t12_unlisted_job_is_candidate_not_confirmed_error():
    result = run_small(make_csv([make_row(job="astronaut")]))
    issues = rule_issues(result, "B3")
    assert any(issue["error_type"] == "unlisted_category_candidate" and issue["classification"] == "candidate" for issue in issues)


def test_t13_unlisted_target_value_is_candidate():
    result = run_small(make_csv([make_row(y="maybe")]))
    issues = rule_issues(result, "B3")
    assert any(issue["column"] == "y" and issue["error_type"] == "unlisted_category_candidate" for issue in issues)


def test_t14_marital_unknown_is_source_conflict_not_unlisted():
    result = run_small(make_csv([make_row(marital="unknown")]))
    issues = rule_issues(result, "B3")
    assert any(issue["error_type"] == "source_definition_conflict" and issue["classification"] == "source_conflict" for issue in issues)
    assert "unlisted_category_candidate" not in {issue["error_type"] for issue in issues}


def test_t15_education_basic_four_years_is_source_conflict():
    result = run_small(make_csv([make_row(education="basic.4y")]))
    issues = rule_issues(result, "B3")
    assert any(issue["error_type"] == "source_definition_conflict" and issue["column"] == "education" for issue in issues)


def test_t16_bank_full_education_value_secondary_is_accepted():
    result = run_small(make_csv([make_row(education="secondary")]))
    assert rule_issues(result, "B3") == []


def test_t17_contact_unknown_is_accepted_for_pinned_snapshot():
    result = run_small(make_csv([make_row(contact="unknown")]))
    assert rule_issues(result, "B3") == []
    assert rule_issues(result, "B2") == []


def test_t18_success_is_a_valid_previous_campaign_outcome():
    result = run_small(make_csv([make_row(poutcome="success")]))
    assert rule_issues(result, "B3") == []


def test_t19_unlisted_month_is_candidate():
    result = run_small(make_csv([make_row(month="foo")]))
    issues = rule_issues(result, "B3")
    assert any(issue["column"] == "month" and issue["error_type"] == "unlisted_category_candidate" for issue in issues)


def test_t20_education_high_school_is_source_conflict():
    result = run_small(make_csv([make_row(education="high.school")]))
    issues = rule_issues(result, "B3")
    assert any(issue["error_type"] == "source_definition_conflict" and issue["classification"] == "source_conflict" for issue in issues)


def test_t21_integer_age_at_observed_minimum_is_accepted():
    result = run_small(make_csv([make_row(age="18")]))
    assert rule_issues(result, "B4") == []


def test_t22_fractional_age_is_non_integer_candidate():
    result = run_small(make_csv([make_row(age="18.5")]))
    issues = rule_issues(result, "B4")
    assert any(issue["column"] == "age" and issue["error_type"] == "non_integer_numeric_candidate" for issue in issues)


def test_t23_negative_balance_is_accepted():
    result = run_small(make_csv([make_row(balance="-12")]))
    assert rule_issues(result, "B4") == []


def test_t24_fractional_balance_is_non_integer_candidate():
    result = run_small(make_csv([make_row(balance="12.5")]))
    issues = rule_issues(result, "B4")
    assert any(issue["column"] == "balance" and issue["error_type"] == "non_integer_numeric_candidate" for issue in issues)


def test_t25_day_one_and_thirty_one_are_accepted():
    result = run_small(make_csv([make_row(day="1"), make_row(day="31")]))
    assert rule_issues(result, "B4") == []


def test_t26_day_outside_one_to_thirty_one_is_candidate():
    result = run_small(make_csv([make_row(day="0"), make_row(day="32")]))
    issues = [issue for issue in rule_issues(result, "B4") if issue["column"] == "day"]
    assert len(issues) == 2
    assert {issue["observed_value"] for issue in issues} == {"0", "32"}


def test_t27_zero_duration_is_valid_and_negative_duration_is_candidate():
    result = run_small(make_csv([make_row(duration="0"), make_row(duration="-1")]))
    issues = [issue for issue in rule_issues(result, "B4") if issue["column"] == "duration"]
    assert len(issues) == 1
    assert issues[0]["observed_value"] == "-1"


def test_t28_campaign_and_previous_lower_bounds_are_enforced():
    rows = [make_row(campaign="1", previous="0"), make_row(campaign="0"), make_row(previous="-1")]
    result = run_small(make_csv(rows))
    issues = [issue for issue in rule_issues(result, "B4") if issue["column"] in {"campaign", "previous"}]
    assert {issue["column"] for issue in issues} == {"campaign", "previous"}


def test_t29_pdays_minus_one_is_valid_sentinel():
    result = run_small(make_csv([make_row(pdays="-1")]))
    assert rule_issues(result, "B5") == []


def test_t30_pdays_zero_is_valid():
    result = run_small(make_csv([make_row(pdays="0")]))
    assert rule_issues(result, "B5") == []


def test_t31_positive_pdays_is_valid():
    result = run_small(make_csv([make_row(pdays="120")]))
    assert rule_issues(result, "B5") == []


def test_t32_pdays_below_minus_one_is_candidate():
    result = run_small(make_csv([make_row(pdays="-2")]))
    issues = rule_issues(result, "B5")
    assert any(issue["error_type"] == "pdays_below_allowed_range" and issue["classification"] == "candidate" for issue in issues)


def test_t33_unknown_categories_and_pdays_sentinel_are_preserved():
    row = make_row(job="unknown", education="unknown", contact="unknown", poutcome="unknown", pdays="-1")
    result = run_small(make_csv([row]))
    assert rule_issues(result, "B2") == []
    assert rule_issues(result, "B5") == []
    assert rule_issues(result, "B3") == []


def test_t34_two_exact_rows_report_both_members():
    row = make_row()
    result = run_small(make_csv([row, row.copy()]))
    issues = rule_issues(result, "B6")
    assert len(issues) == 2
    assert all(issue["error_type"] == "exact_duplicate_row" for issue in issues)


def test_t35_three_exact_rows_report_all_members():
    row = make_row()
    result = run_small(make_csv([row, row.copy(), row.copy()]))
    issues = rule_issues(result, "B6")
    assert len(issues) == 3
    assert all(issue["error_type"] == "exact_duplicate_row" for issue in issues)


def test_t36_rows_differing_in_one_field_are_not_exact_duplicates():
    result = run_small(make_csv([make_row(), make_row(balance="101")]))
    assert rule_issues(result, "B6") == []


def test_t37_duplicate_check_does_not_change_input_rows():
    row = make_row()
    source = StringIO(make_csv([row, row.copy()]))
    original = source.getvalue()
    result = run_small(source)
    assert source.getvalue() == original
    assert len(rule_issues(result, "B6")) == 2


def test_t38_unsupported_input_type_raises_type_error():
    with pytest.raises(TypeError):
        run_bank_quality_checks(123)


def test_t39_empty_csv_reports_missing_header():
    result = run_bank_quality_checks("")
    assert any(issue["error_type"] == "missing_header" for issue in rule_issues(result, "B1"))


def test_t40_empty_pdays_does_not_produce_b5_numeric_issue():
    result = run_small(make_csv([make_row(pdays="")]))
    assert rule_issues(result, "B5") == []


def test_t41_nonnumeric_pdays_is_reported_as_candidate():
    result = run_small(make_csv([make_row(pdays="abc")]))
    issues = rule_issues(result, "B5")
    assert any(
        issue["error_type"] == "non_numeric_candidate"
        and issue["column"] == "pdays"
        and issue["classification"] == "candidate"
        for issue in issues
    )


def test_t42_fractional_pdays_is_reported_as_noninteger_candidate():
    result = run_small(make_csv([make_row(pdays="1.5")]))
    issues = rule_issues(result, "B5")
    assert any(
        issue["error_type"] == "non_integer_numeric_candidate"
        and issue["column"] == "pdays"
        and issue["classification"] == "candidate"
        for issue in issues
    )


def test_t43_overwide_row_reports_width_and_preserves_input():
    values = [make_row()[column] for column in EXPECTED_COLUMNS] + ["extra-field"]
    source = StringIO(make_csv([values]))
    original = source.getvalue()

    result = run_small(source)
    issues = [
        issue for issue in rule_issues(result, "B1")
        if issue["error_type"] == "row_width_mismatch"
    ]

    assert len(issues) == 1
    assert issues[0]["record_index"] == 1
    assert issues[0]["observed_value"] == 18
    assert issues[0]["expected_value"] == 17
    assert source.getvalue() == original
