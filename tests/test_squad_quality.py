"""Synthetic-only tests for the SQuAD-specific quality checker."""

from squad_quality_checker import run_squad_quality_checks


def make_question(question_id="q1", question="Where?", impossible=False, answers=None):
    if answers is None:
        answers = [] if impossible else [{"text": "answer", "answer_start": 0}]
    return {
        "id": question_id,
        "question": question,
        "is_impossible": impossible,
        "answers": answers,
    }


def make_dataset(questions, context="answer is here"):
    return {
        "version": "v2.0",
        "data": [
            {
                "title": "Synthetic article",
                "paragraphs": [{"context": context, "qas": questions}],
            }
        ],
    }


def rule_issues(result, rule_id):
    return [issue for issue in result["issues"] if issue["rule_id"] == rule_id]


def test_t01_unique_question_ids_pass_r1():
    result = run_squad_quality_checks(
        make_dataset([make_question("q1"), make_question("q2")])
    )
    assert result["summary"]["R1"] == {"checked": 2, "passed": 2, "issue_count": 0}


def test_t02_duplicate_id_across_paragraphs_reports_both_records():
    data = make_dataset([make_question("dup")])
    data["data"][0]["paragraphs"].append(
        {"context": "answer is here", "qas": [make_question("dup")]}
    )
    issues = rule_issues(run_squad_quality_checks(data), "R1")
    assert len(issues) == 2
    assert {issue["question_id"] for issue in issues} == {"dup"}


def test_t03_id_repeated_three_times_reports_all_records():
    result = run_squad_quality_checks(
        make_dataset([make_question("dup") for _ in range(3)])
    )
    assert len(rule_issues(result, "R1")) == 3


def test_t04_missing_question_id_is_reported_by_r2():
    question = make_question()
    del question["id"]
    issues = rule_issues(run_squad_quality_checks(make_dataset([question])), "R2")
    assert any(issue["error_type"] == "missing_field" and issue["location"].endswith(".id") for issue in issues)


def test_t05_empty_question_id_is_reported_by_r2_not_r1():
    result = run_squad_quality_checks(make_dataset([make_question("")]))
    assert rule_issues(result, "R1") == []
    assert any(issue["error_type"] == "empty_field" for issue in rule_issues(result, "R2"))


def test_t06_missing_context_is_reported_by_r2():
    data = make_dataset([make_question()])
    del data["data"][0]["paragraphs"][0]["context"]
    issues = rule_issues(run_squad_quality_checks(data), "R2")
    assert any(issue["error_type"] == "missing_field" and issue["location"].endswith(".context") for issue in issues)


def test_t07_missing_answers_field_is_reported_by_r2():
    question = make_question()
    del question["answers"]
    issues = rule_issues(run_squad_quality_checks(make_dataset([question])), "R2")
    assert any(issue["error_type"] == "missing_field" and issue["location"].endswith(".answers") for issue in issues)


def test_t08_impossible_question_may_have_empty_answers():
    result = run_squad_quality_checks(
        make_dataset([make_question(impossible=True, answers=[])])
    )
    assert rule_issues(result, "R2") == []
    assert rule_issues(result, "R3") == []


def test_t09_missing_answer_text_is_reported_by_r2():
    question = make_question(answers=[{"answer_start": 0}])
    issues = rule_issues(run_squad_quality_checks(make_dataset([question])), "R2")
    assert any(issue["error_type"] == "missing_field" and issue["location"].endswith(".text") for issue in issues)


def test_t10_boolean_answer_start_is_invalid_type_in_r2():
    question = make_question(answers=[{"text": "answer", "answer_start": True}])
    issues = rule_issues(run_squad_quality_checks(make_dataset([question])), "R2")
    assert any(issue["error_type"] == "invalid_field_type" and issue["location"].endswith(".answer_start") for issue in issues)


def test_t11_impossible_true_with_empty_answers_passes_r3():
    result = run_squad_quality_checks(
        make_dataset([make_question(impossible=True, answers=[])])
    )
    assert result["summary"]["R3"]["checked"] == 1
    assert rule_issues(result, "R3") == []


def test_t12_impossible_true_with_answers_is_reported_by_r3():
    question = make_question(impossible=True, answers=[{"text": "answer", "answer_start": 0}])
    assert len(rule_issues(run_squad_quality_checks(make_dataset([question])), "R3")) == 1


def test_t13_answerable_question_with_empty_answers_is_reported_by_r3():
    question = make_question(impossible=False, answers=[])
    assert len(rule_issues(run_squad_quality_checks(make_dataset([question])), "R3")) == 1


def test_t14_integer_is_impossible_flag_is_invalid_and_r3_skips_it():
    question = make_question(impossible=1, answers=[])
    result = run_squad_quality_checks(make_dataset([question]))
    assert any(issue["error_type"] == "invalid_field_type" for issue in rule_issues(result, "R2"))
    assert result["summary"]["R3"]["checked"] == 0


def test_t15_negative_answer_start_is_reported_by_r4():
    question = make_question(answers=[{"text": "answer", "answer_start": -1}])
    assert len(rule_issues(run_squad_quality_checks(make_dataset([question])), "R4")) == 1


def test_t16_answer_ending_at_context_length_passes_r4():
    question = make_question(answers=[{"text": "answer", "answer_start": 0}])
    result = run_squad_quality_checks(make_dataset([question], context="answer"))
    assert result["summary"]["R4"]["checked"] == 1
    assert rule_issues(result, "R4") == []


def test_t17_answer_past_context_by_one_character_is_reported_by_r4():
    question = make_question(answers=[{"text": "answer!", "answer_start": 0}])
    assert len(rule_issues(run_squad_quality_checks(make_dataset([question], "answer")), "R4")) == 1


def test_t18_boolean_answer_start_is_reported_by_r2_and_skipped_by_r4():
    question = make_question(answers=[{"text": "answer", "answer_start": True}])
    result = run_squad_quality_checks(make_dataset([question]))
    assert any(issue["error_type"] == "invalid_field_type" for issue in rule_issues(result, "R2"))
    assert result["summary"]["R4"]["checked"] == 0


def test_t19_exact_answer_text_match_passes_r5():
    question = make_question(answers=[{"text": "answer", "answer_start": 4}])
    result = run_squad_quality_checks(make_dataset([question], "the answer"))
    assert result["summary"]["R5"]["checked"] == 1
    assert rule_issues(result, "R5") == []


def test_t20_answer_text_mismatch_is_reported_by_r5():
    question = make_question(answers=[{"text": "Answer", "answer_start": 4}])
    assert len(rule_issues(run_squad_quality_checks(make_dataset([question], "the answer")), "R5")) == 1


def test_t21_out_of_bounds_answer_is_skipped_by_r5():
    question = make_question(answers=[{"text": "answer!", "answer_start": 0}])
    result = run_squad_quality_checks(make_dataset([question], "answer"))
    assert rule_issues(result, "R4")
    assert result["summary"]["R5"]["checked"] == 0
    assert rule_issues(result, "R5") == []


def test_t22_unicode_answer_text_matches_exactly():
    question = make_question(answers=[{"text": "答案", "answer_start": 2}])
    result = run_squad_quality_checks(make_dataset([question], "文章答案"))
    assert rule_issues(result, "R5") == []


def test_t23_mixed_valid_answerable_and_impossible_data_passes_all_rules():
    questions = [
        make_question("answerable", answers=[{"text": "answer", "answer_start": 0}]),
        make_question("impossible", impossible=True, answers=[]),
    ]
    result = run_squad_quality_checks(make_dataset(questions))
    assert all(result["summary"][rule_id]["issue_count"] == 0 for rule_id in ("R1", "R2", "R3", "R4", "R5"))


def test_t24_non_dictionary_paragraph_is_reported_without_crashing():
    data = {"version": "v2.0", "data": [{"paragraphs": [None]}]}
    result = run_squad_quality_checks(data)
    assert any(issue["error_type"] == "invalid_container" for issue in rule_issues(result, "R2"))


def test_t25_non_dictionary_root_is_reported_without_crashing():
    result = run_squad_quality_checks(None)
    issues = rule_issues(result, "R2")
    assert len(issues) == 1
    assert issues[0]["location"] == "$"
    assert issues[0]["error_type"] == "invalid_container"


def test_t26_data_not_a_list_is_reported_by_r2():
    result = run_squad_quality_checks({"version": "v2.0", "data": {}})
    issues = rule_issues(result, "R2")
    assert len(issues) == 1
    assert issues[0]["location"] == "data"
    assert issues[0]["error_type"] == "invalid_field_type"


def test_t27_article_not_a_dictionary_is_reported_by_r2():
    result = run_squad_quality_checks({"version": "v2.0", "data": [None]})
    issues = rule_issues(result, "R2")
    assert len(issues) == 1
    assert issues[0]["location"] == "data[0]"
    assert issues[0]["error_type"] == "invalid_container"


def test_t28_paragraphs_not_a_list_is_reported_by_r2():
    result = run_squad_quality_checks({
        "version": "v2.0",
        "data": [{"title": "Synthetic article", "paragraphs": None}],
    })
    issues = rule_issues(result, "R2")
    assert len(issues) == 1
    assert issues[0]["location"] == "data[0].paragraphs"
    assert issues[0]["error_type"] == "invalid_field_type"


def test_t29_paragraph_not_a_dictionary_is_reported_by_r2():
    result = run_squad_quality_checks({
        "version": "v2.0",
        "data": [{"title": "Synthetic article", "paragraphs": [None]}],
    })
    issues = rule_issues(result, "R2")
    assert len(issues) == 1
    assert issues[0]["location"] == "data[0].paragraphs[0]"
    assert issues[0]["error_type"] == "invalid_container"


def test_t30_qas_not_a_list_is_reported_by_r2():
    paragraph = {"context": "synthetic context", "qas": None}
    result = run_squad_quality_checks({
        "version": "v2.0",
        "data": [{"title": "Synthetic article", "paragraphs": [paragraph]}],
    })
    issues = rule_issues(result, "R2")
    assert len(issues) == 1
    assert issues[0]["location"] == "data[0].paragraphs[0].qas"
    assert issues[0]["error_type"] == "invalid_field_type"


def test_t31_question_not_a_dictionary_is_reported_by_r2():
    paragraph = {"context": "synthetic context", "qas": [None]}
    result = run_squad_quality_checks({
        "version": "v2.0",
        "data": [{"title": "Synthetic article", "paragraphs": [paragraph]}],
    })
    issues = rule_issues(result, "R2")
    assert len(issues) == 1
    assert issues[0]["location"] == "data[0].paragraphs[0].qas[0]"
    assert issues[0]["error_type"] == "invalid_container"


def test_t32_missing_root_version_is_reported_by_r2():
    data = make_dataset([make_question()])
    del data["version"]

    issues = rule_issues(run_squad_quality_checks(data), "R2")

    assert any(
        issue["location"] == "version" and issue["error_type"] == "missing_field"
        for issue in issues
    )


def test_t33_missing_article_title_is_reported_by_r2():
    data = make_dataset([make_question()])
    del data["data"][0]["title"]

    issues = rule_issues(run_squad_quality_checks(data), "R2")

    assert any(
        issue["location"] == "data[0].title" and issue["error_type"] == "missing_field"
        for issue in issues
    )


def test_t34_version_and_title_are_accepted_by_r2():
    result = run_squad_quality_checks(make_dataset([make_question()]))

    assert rule_issues(result, "R2") == []
    assert result["summary"]["R2"]["issue_count"] == 0
