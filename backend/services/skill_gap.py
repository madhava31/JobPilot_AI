from collections import Counter


def analyze_skill_gap(skills, matches):

    if not matches:
        return {
            "skill_gap": [],
            "priority_skill_gaps": []
        }

    frequency = Counter()
    order = []
    for match in matches:
        for skill in match.get("missing_skills", []):
            if not isinstance(skill, str) or not skill.strip():
                continue
            cleaned = skill.strip()
            frequency[cleaned] += 1
            if cleaned not in order:
                order.append(cleaned)

    ranked = sorted(
        frequency.items(),
        key=lambda item: (-item[1], order.index(item[0]))
    )
    ranked = [{"skill": skill, "frequency": freq} for skill, freq in ranked[:10]]
    return {
        "skill_gap": [item["skill"] for item in ranked],
        "priority_skill_gaps": ranked
    }
