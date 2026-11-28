"""Read-only structural and annotation checks for SQuAD v2 JSON data."""


def _issue(rule_id, question_id, location, error_type, details):
    return {
        "rule_id": rule_id,
        "question_id": question_id,
        "location": location,
        "error_type": error_type,
        "details": details,
    }


def _result(checked, issues):
    return {
        "checked": checked,
        "passed": checked - len(issues),
        "issue_count": len(issues),
        "issues": issues,
    }


def _iter_questions(data):
    if not isinstance(data, dict):
        return

    articles = data.get("data")
    if not isinstance(articles, list):
        return

    for article_index, article in enumerate(articles):
        if not isinstance(article, dict):
            continue
        paragraphs = article.get("paragraphs")
        if not isinstance(paragraphs, list):
            continue

        for paragraph_index, paragraph in enumerate(paragraphs):
            if not isinstance(paragraph, dict):
                continue
            questions = paragraph.get("qas")
            if not isinstance(questions, list):
                continue

            for question_index, question in enumerate(questions):
                if isinstance(question, dict):
                    location = (
                        f"data[{article_index}].paragraphs[{paragraph_index}]"
                        f".qas[{question_index}]"
                    )
                    yield question, paragraph, location


def check_question_id_uniqueness(data):
    """Check that each non-empty string question ID occurs once."""
    entries = {}
    for question, paragraph, location in _iter_questions(data):
        question_id = question.get("id")
        if isinstance(question_id, str) and question_id:
            entries.setdefault(question_id, []).append(location)

    issues = []
    for question_id, locations in entries.items():
        if len(locations) > 1:
            for location in locations:
                issues.append(
                    _issue(
                        "R1",
                        question_id,
                        f"{location}.id",
                        "duplicate_question_id",
                        f"Question ID occurs {len(locations)} times.",
                    )
                )
    return _result(sum(map(len, entries.values())), issues)


def check_required_fields(data):
    """Check required SQuAD fields and their basic types by JSON level."""
    issues = []
    checked = 0

    def check_field(obj, key, location, question_id, expected, non_empty=False):
        nonlocal checked
        checked += 1
        if key not in obj:
            issues.append(
                _issue("R2", question_id, location, "missing_field", f"Missing {key}.")
            )
            return

        value = obj[key]
        if expected == "integer":
            valid_type = isinstance(value, int) and not isinstance(value, bool)
        else:
            valid_type = isinstance(value, expected)
        if not valid_type:
            issues.append(
                _issue(
                    "R2",
                    question_id,
                    location,
                    "invalid_field_type",
                    f"{key} must be {expected}.",
                )
            )
        elif non_empty and not value:
            issues.append(
                _issue("R2", question_id, location, "empty_field", f"{key} must not be empty.")
            )

    if not isinstance(data, dict):
        return _result(
            1,
            [_issue("R2", None, "$", "invalid_container", "Root must be an object.")],
        )

    check_field(data, "version", "version", None, str, True)
    check_field(data, "data", "data", None, list)
    articles = data.get("data")
    if not isinstance(articles, list):
        return _result(checked, issues)

    for article_index, article in enumerate(articles):
        article_path = f"data[{article_index}]"
        if not isinstance(article, dict):
            checked += 1
            issues.append(
                _issue("R2", None, article_path, "invalid_container", "Article must be an object.")
            )
            continue

        check_field(article, "title", f"{article_path}.title", None, str, True)
        check_field(article, "paragraphs", f"{article_path}.paragraphs", None, list)
        paragraphs = article.get("paragraphs")
        if not isinstance(paragraphs, list):
            continue

        for paragraph_index, paragraph in enumerate(paragraphs):
            paragraph_path = f"{article_path}.paragraphs[{paragraph_index}]"
            if not isinstance(paragraph, dict):
                checked += 1
                issues.append(
                    _issue(
                        "R2", None, paragraph_path, "invalid_container", "Paragraph must be an object."
                    )
                )
                continue

            check_field(paragraph, "context", f"{paragraph_path}.context", None, str, True)
            check_field(paragraph, "qas", f"{paragraph_path}.qas", None, list)
            questions = paragraph.get("qas")
            if not isinstance(questions, list):
                continue

            for question_index, question in enumerate(questions):
                question_path = f"{paragraph_path}.qas[{question_index}]"
                if not isinstance(question, dict):
                    checked += 1
                    issues.append(
                        _issue(
                            "R2", None, question_path, "invalid_container", "Question must be an object."
                        )
                    )
                    continue

                question_id = question.get("id")
                check_field(question, "id", f"{question_path}.id", question_id, str, True)
                check_field(question, "question", f"{question_path}.question", question_id, str, True)
                check_field(
                    question, "is_impossible", f"{question_path}.is_impossible", question_id, bool
                )
                check_field(question, "answers", f"{question_path}.answers", question_id, list)
                answers = question.get("answers")
                if not isinstance(answers, list):
                    continue

                for answer_index, answer in enumerate(answers):
                    answer_path = f"{question_path}.answers[{answer_index}]"
                    if not isinstance(answer, dict):
                        checked += 1
                        issues.append(
                            _issue(
                                "R2", question_id, answer_path, "invalid_container", "Answer must be an object."
                            )
                        )
                        continue

                    check_field(answer, "text", f"{answer_path}.text", question_id, str, True)
                    check_field(
                        answer,
                        "answer_start",
                        f"{answer_path}.answer_start",
                        question_id,
                        "integer",
                    )

    return _result(checked, issues)


def check_answer_consistency(data):
    """Check the relation between is_impossible and the answers list."""
    checked = 0
    issues = []
    for question, paragraph, location in _iter_questions(data):
        impossible = question.get("is_impossible")
        answers = question.get("answers")
        if not isinstance(impossible, bool) or not isinstance(answers, list):
            continue

        checked += 1
        if impossible and answers:
            issues.append(
                _issue(
                    "R3",
                    question.get("id"),
                    f"{location}.answers",
                    "impossible_has_answers",
                    "An impossible question must have an empty answers list.",
                )
            )
        elif not impossible and not answers:
            issues.append(
                _issue(
                    "R3",
                    question.get("id"),
                    f"{location}.answers",
                    "answerable_has_no_answers",
                    "An answerable question must have at least one answer.",
                )
            )
    return _result(checked, issues)


def _iter_valid_answer_spans(data):
    for question, paragraph, location in _iter_questions(data):
        context = paragraph.get("context")
        answers = question.get("answers")
        if not isinstance(context, str) or not isinstance(answers, list):
            continue
        for answer_index, answer in enumerate(answers):
            if not isinstance(answer, dict):
                continue
            text = answer.get("text")
            start = answer.get("answer_start")
            if (
                isinstance(text, str)
                and text
                and isinstance(start, int)
                and not isinstance(start, bool)
            ):
                answer_path = f"{location}.answers[{answer_index}]"
                yield question, context, text, start, answer_path


def check_answer_boundaries(data):
    """Check answer_start and answer text stay within the paragraph context."""
    issues = []
    checked = 0
    for question, context, text, start, location in _iter_valid_answer_spans(data):
        checked += 1
        if start < 0 or start + len(text) > len(context):
            issues.append(
                _issue(
                    "R4",
                    question.get("id"),
                    f"{location}.answer_start",
                    "answer_out_of_bounds",
                    "Answer span must be within the context string.",
                )
            )
    return _result(checked, issues)


def check_answer_text_match(data):
    """Check that answer_start selects the exact answer text from context."""
    issues = []
    checked = 0
    for question, context, text, start, location in _iter_valid_answer_spans(data):
        if start < 0 or start + len(text) > len(context):
            continue
        checked += 1
        extracted = context[start : start + len(text)]
        if extracted != text:
            issues.append(
                _issue(
                    "R5",
                    question.get("id"),
                    location,
                    "answer_text_mismatch",
                    f"Expected {text!r}, extracted {extracted!r}.",
                )
            )
    return _result(checked, issues)


def run_squad_quality_checks(data):
    """Run R1-R5 and return per-rule counts plus a combined issue list."""
    results = {
        "R1": check_question_id_uniqueness(data),
        "R2": check_required_fields(data),
        "R3": check_answer_consistency(data),
        "R4": check_answer_boundaries(data),
        "R5": check_answer_text_match(data),
    }
    summary = {
        rule_id: {
            "checked": result["checked"],
            "passed": result["passed"],
            "issue_count": result["issue_count"],
        }
        for rule_id, result in results.items()
    }
    issues = [issue for result in results.values() for issue in result["issues"]]
    return {"summary": summary, "issues": issues}
