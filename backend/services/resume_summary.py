import re


def _infer_education_level(resume_text: str) -> str:
    text = (resume_text or "").lower()
    if "final year" in text or "final-year" in text:
        return "Final-year student"
    if "student" in text:
        return "Student"
    if re.search(r"\bb\.?tech\b|\bb\.?e\b|\bbsc\b", text):
        return "Undergraduate"
    if re.search(r"\bm\.?tech\b|\bm\.?e\b|\bmsc\b", text):
        return "Postgraduate"
    return "Technical background"


def _highlight_skills(skills):
    preferred = ["Python", "FastAPI", "LangGraph", "LangChain", "Docker", "AWS", "SQL", "TensorFlow"]
    skills = [skill for skill in (skills or []) if isinstance(skill, str) and skill.strip()]
    ordered = []
    seen = set()
    for name in preferred:
        for skill in skills:
            if skill.lower() == name.lower() and skill.lower() not in seen:
                ordered.append(skill)
                seen.add(skill.lower())
                break
    for skill in skills:
        key = skill.lower()
        if key not in seen:
            ordered.append(skill)
            seen.add(key)
        if len(ordered) >= 6:
            break
    return ", ".join(ordered[:6]) if ordered else "modern AI and backend tools"


def generate_summary(resume_text, skills=None):
    education = _infer_education_level(resume_text)
    strong_skills = _highlight_skills(skills)
    return "\n".join(
        [
            f"- {education} with hands-on experience building AI and backend projects.",
            f"- Strongest technologies include {strong_skills}.",
            "- Built resume analysis, job matching, and workflow automation projects.",
            "- Focused on practical, production-ready AI application development.",
        ]
    )
