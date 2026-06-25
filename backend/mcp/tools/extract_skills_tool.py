from services.skill_extractor import extract_skills_ai


def run(resume_text: str):
    return extract_skills_ai(resume_text)

