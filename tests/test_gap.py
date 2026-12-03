from skill_gap.gap import compare_skills, rank_missing_skills

ROLE_SKILLS = [
    {"name": "python", "requirement_type": "Required"},
    {"name": "sql", "requirement_type": "Required"},
    {"name": "docker", "requirement_type": "Preferred"},
]


def test_splits_known_and_missing():
    result = compare_skills(["python", "git"], ROLE_SKILLS)
    assert result["known_skills"] == ["python"]
    assert result["missing_skills"] == [
        {"name": "sql", "requirement_type": "Required"},
        {"name": "docker", "requirement_type": "Preferred"},
    ]


def test_cleans_case_and_spaces():
    result = compare_skills(["Python", " sql "], ROLE_SKILLS)
    assert result["known_skills"] == ["python", "sql"]
    assert result["missing_skills"] == [
        {"name": "docker", "requirement_type": "Preferred"}
    ]


def test_user_has_no_skills():
    result = compare_skills([], ROLE_SKILLS)
    assert result["known_skills"] == []
    assert result["missing_skills"] == ROLE_SKILLS


def test_role_has_no_skills():
    result = compare_skills(["python"], [])
    assert result == {"known_skills": [], "missing_skills": []}


def test_user_has_everything():
    result = compare_skills(["python", "sql", "docker"], ROLE_SKILLS)
    assert result["known_skills"] == ["python", "sql", "docker"]
    assert result["missing_skills"] == []


def test_rank_puts_required_before_preferred():
    missing = [
        {"name": "docker", "requirement_type": "Preferred"},
        {"name": "sql", "requirement_type": "Required"},
    ]
    result = rank_missing_skills(missing)
    assert result == [
        {"name": "sql", "requirement_type": "Required", "priority": "High"},
        {"name": "docker", "requirement_type": "Preferred", "priority": "Medium"},
    ]


def test_rank_keeps_order_within_required():
    missing = [
        {"name": "sql", "requirement_type": "Required"},
        {"name": "python", "requirement_type": "Required"},
    ]
    result = rank_missing_skills(missing)
    assert [item["name"] for item in result] == ["sql", "python"]
    assert all(item["priority"] == "High" for item in result)


def test_rank_empty_list():
    assert rank_missing_skills([]) == []


def test_rank_does_not_change_input():
    missing = [
        {"name": "docker", "requirement_type": "Preferred"},
        {"name": "sql", "requirement_type": "Required"},
    ]
    rank_missing_skills(missing)
    assert missing == [
        {"name": "docker", "requirement_type": "Preferred"},
        {"name": "sql", "requirement_type": "Required"},
    ]
