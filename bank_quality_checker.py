"""Read-only B1-B6 checks for the pinned UCI Bank Marketing CSV snapshot."""

import csv
from collections import Counter
from decimal import Decimal, InvalidOperation
from io import StringIO

import pandas as pd


EXPECTED_COLUMNS = (
    "age", "job", "marital", "education", "default", "balance",
    "housing", "loan", "contact", "day", "month", "duration",
    "campaign", "pdays", "previous", "poutcome", "y",
)
EXPECTED_RECORD_COUNT = 45_211

CATEGORY_DOMAINS = {
    "job": {
        "admin.", "blue-collar", "entrepreneur", "housemaid", "management",
        "retired", "self-employed", "services", "student", "technician",
        "unemployed", "unknown",
    },
    "marital": {"divorced", "married", "single"},
    "education": {"primary", "secondary", "tertiary", "unknown"},
    "default": {"yes", "no"},
    "housing": {"yes", "no"},
    "loan": {"yes", "no"},
    "contact": {"cellular", "telephone", "unknown"},
    "month": {"jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"},
    "poutcome": {"unknown", "other", "failure", "success"},
    "y": {"yes", "no"},
}
SOURCE_CONFLICTS = {
    "marital": {"unknown"},
    "education": {
        "basic.4y", "basic.6y", "basic.9y", "high.school", "illiterate",
        "professional.course", "university.degree",
    },
}
UNKNOWN_FIELDS = ("job", "education", "contact", "poutcome")
NUMERIC_FIELDS = ("age", "balance", "day", "duration", "campaign", "previous")


def _issue(rule_id, record_index, column, error_type, observed_value, expected_value, classification):
    return {
        "rule_id": rule_id,
        "record_index": record_index,
        "column": column,
        "error_type": error_type,
        "observed_value": observed_value,
        "expected_value": expected_value,
        "classification": classification,
    }


def _summary(checked, issues):
    return {
        "checked": checked,
        "passed": max(0, checked - len(issues)),
        "issue_count": len(issues),
    }


def _read_text(source):
    if isinstance(source, str):
        return source
    if isinstance(source, StringIO):
        return source.getvalue()
    raise TypeError("source must be CSV text or io.StringIO")


def _decimal(value):
    try:
        number = Decimal(value.strip())
    except (InvalidOperation, AttributeError):
        return None
    return number if number.is_finite() else None


def run_bank_quality_checks(source):
    """Run B1-B6 on semicolon-separated CSV text or a StringIO buffer."""
    text = _read_text(source)
    raw_rows = list(csv.reader(StringIO(text), delimiter=";"))
    if raw_rows:
        header, records = raw_rows[0], raw_rows[1:]
    else:
        header, records = [], []

    if records:
        parsed_rows = StringIO()
        csv.writer(parsed_rows, delimiter=";", lineterminator="\n").writerows(records)
        parsed_rows.seek(0)
        width = max(map(len, raw_rows))
        frame = pd.read_csv(
            parsed_rows,
            sep=";",
            header=None,
            names=list(range(width)),
            skip_blank_lines=False,
        )
    else:
        frame = pd.DataFrame(columns=header)

    issues_by_rule = {f"B{i}": [] for i in range(1, 7)}

    # B1: report schema errors separately from snapshot-size differences.
    header_counts = Counter(header)
    if not header:
        issues_by_rule["B1"].append(
            _issue("B1", None, None, "missing_header", None, list(EXPECTED_COLUMNS), "confirmed")
        )
    for column, count in header_counts.items():
        if count > 1:
            issues_by_rule["B1"].append(
                _issue("B1", None, column, "duplicate_column", count, 1, "confirmed")
            )
    for column in EXPECTED_COLUMNS:
        if column not in header:
            issues_by_rule["B1"].append(
                _issue("B1", None, column, "missing_column", None, column, "confirmed")
            )
    for column in header:
        if column not in EXPECTED_COLUMNS:
            issues_by_rule["B1"].append(
                _issue("B1", None, column, "extra_column", column, list(EXPECTED_COLUMNS), "confirmed")
            )
    if len(header) == len(EXPECTED_COLUMNS) and set(header) == set(EXPECTED_COLUMNS) and tuple(header) != EXPECTED_COLUMNS:
        issues_by_rule["B1"].append(
            _issue("B1", None, None, "column_order_mismatch", header, list(EXPECTED_COLUMNS), "confirmed")
        )
    for record_index, row in enumerate(records, start=1):
        if len(row) != len(header):
            issues_by_rule["B1"].append(
                _issue("B1", record_index, None, "row_width_mismatch", len(row), len(header), "confirmed")
            )
    if len(records) != EXPECTED_RECORD_COUNT:
        issues_by_rule["B1"].append(
            _issue(
                "B1", None, None, "snapshot_record_count_mismatch",
                len(records), EXPECTED_RECORD_COUNT, "candidate",
            )
        )

    # B2: retain the raw cell text while using pandas' default NA parsing.
    b2 = issues_by_rule["B2"]
    b2_checked = 0
    for row_index, row in enumerate(records):
        for column_index, column in enumerate(header):
            b2_checked += 1
            raw_value = row[column_index] if column_index < len(row) else None
            parsed_value = (
                frame.iat[row_index, column_index]
                if row_index < frame.shape[0] and column_index < frame.shape[1]
                else None
            )
            if raw_value == "":
                b2.append(
                    _issue("B2", row_index + 1, column, "raw_empty_cell", "", "non-empty value", "confirmed")
                )
            elif isinstance(raw_value, str) and not raw_value.strip():
                b2.append(
                    _issue("B2", row_index + 1, column, "whitespace_only_candidate", raw_value, "non-whitespace value", "candidate")
                )
            elif raw_value is None or pd.isna(parsed_value):
                b2.append(
                    _issue("B2", row_index + 1, column, "parsed_null", raw_value, "non-null value", "confirmed")
                )

    # B3: values from conflicting UCI definitions remain a separate class.
    b3 = issues_by_rule["B3"]
    b3_checked = 0
    unknown_counts = {column: 0 for column in UNKNOWN_FIELDS}
    for row_index, row in enumerate(records):
        for column_index, column in enumerate(header):
            if column not in CATEGORY_DOMAINS or column_index >= len(row):
                continue
            value = row[column_index]
            b3_checked += 1
            if column in unknown_counts and value == "unknown":
                unknown_counts[column] += 1
            if value in SOURCE_CONFLICTS.get(column, set()):
                b3.append(
                    _issue("B3", row_index + 1, column, "source_definition_conflict", value, sorted(CATEGORY_DOMAINS[column]), "source_conflict")
                )
            elif value not in CATEGORY_DOMAINS[column]:
                b3.append(
                    _issue("B3", row_index + 1, column, "unlisted_category_candidate", value, sorted(CATEGORY_DOMAINS[column]), "candidate")
                )

    # B4: use documented semantics and frozen project bounds; do not invent maxima.
    b4 = issues_by_rule["B4"]
    b4_checked = 0
    for row_index, row in enumerate(records):
        for column_index, column in enumerate(header):
            if column not in NUMERIC_FIELDS or column_index >= len(row):
                continue
            raw_value = row[column_index]
            if raw_value == "" or not raw_value.strip():
                continue
            parsed_value = frame.iat[row_index, column_index] if row_index < frame.shape[0] and column_index < frame.shape[1] else None
            if pd.isna(parsed_value):
                continue
            b4_checked += 1
            number = _decimal(raw_value)
            if number is None:
                b4.append(
                    _issue("B4", row_index + 1, column, "non_numeric_candidate", raw_value, "finite numeric value", "candidate")
                )
                continue
            if number != number.to_integral_value():
                b4.append(
                    _issue("B4", row_index + 1, column, "non_integer_numeric_candidate", raw_value, "integer", "candidate")
                )
                continue
            lower_bound = {"day": 1, "duration": 0, "campaign": 1, "previous": 0}.get(column)
            upper_bound = 31 if column == "day" else None
            if (lower_bound is not None and number < lower_bound) or (upper_bound is not None and number > upper_bound):
                b4.append(
                    _issue("B4", row_index + 1, column, "numeric_range_candidate", raw_value, f"{lower_bound}..{upper_bound or 'unbounded'}", "candidate")
                )

    # B5: pdays=-1 and categorical unknown are valid special values.
    b5 = issues_by_rule["B5"]
    pdays_minus_one_count = 0
    b5_checked = 0
    if "pdays" in header:
        index = header.index("pdays")
        for row_index, row in enumerate(records):
            if index >= len(row) or row[index] == "" or not row[index].strip():
                continue
            raw_value = row[index]
            b5_checked += 1
            number = _decimal(raw_value)
            if number is None:
                b5.append(
                    _issue("B5", row_index + 1, "pdays", "non_numeric_candidate", raw_value, "-1 or a non-negative integer", "candidate")
                )
            elif number != number.to_integral_value():
                b5.append(
                    _issue("B5", row_index + 1, "pdays", "non_integer_numeric_candidate", raw_value, "integer", "candidate")
                )
            elif number == -1:
                pdays_minus_one_count += 1
            elif number < 0:
                b5.append(
                    _issue("B5", row_index + 1, "pdays", "pdays_below_allowed_range", raw_value, "-1 or >= 0", "candidate")
                )
            else:
                b5_checked += 0
    b5_checked += sum(unknown_counts.values())

    # B6: report every member of each exact, well-formed duplicate group.
    b6 = issues_by_rule["B6"]
    row_keys = [tuple(row) for row in records if len(row) == len(EXPECTED_COLUMNS)]
    duplicate_counts = Counter(row_keys)
    b6_checked = len(row_keys)
    for record_index, row in enumerate(records, start=1):
        key = tuple(row)
        if len(row) == len(EXPECTED_COLUMNS) and duplicate_counts[key] > 1:
            b6.append(
                _issue("B6", record_index, None, "exact_duplicate_row", row, "unique 17-column row", "candidate")
            )

    summary = {
        "B1": _summary(len(EXPECTED_COLUMNS) + len(header) + len(records) + 1, issues_by_rule["B1"]),
        "B2": _summary(b2_checked, b2),
        "B3": _summary(b3_checked, b3),
        "B4": _summary(b4_checked, b4),
        "B5": _summary(b5_checked, b5),
        "B6": _summary(b6_checked, b6),
    }
    summary["B5"]["unknown_counts"] = unknown_counts
    summary["B5"]["pdays_minus_one_count"] = pdays_minus_one_count
    issues = [issue for rule_issues in issues_by_rule.values() for issue in rule_issues]
    return {"summary": summary, "issues": issues}
