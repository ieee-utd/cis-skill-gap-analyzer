def compare_skills(user_skills: list, role_skills: list) -> dict:
    """Split a role's skills into ones the user has and ones they are missing."""
    user_set = {skill.strip().lower() for skill in user_skills}

    known_skills = []
    missing_skills = []

    for item in role_skills:
        name = item["name"].strip().lower()
        if name in user_set:
            known_skills.append(name)
        else:
            missing_skills.append(item)

    return {"known_skills": known_skills, "missing_skills": missing_skills}


def rank_missing_skills(missing_skills: list) -> list:
    """Sort missing skills so Required come before Preferred, and add a priority."""
    ordered = sorted(
        missing_skills,
        key=lambda item: 0 if item["requirement_type"] == "Required" else 1,
    )

    ranked = []
    for item in ordered:
        priority = "High" if item["requirement_type"] == "Required" else "Medium"
        ranked.append({**item, "priority": priority})

    return ranked
