from services.resume_summary import generate_summary


def run(resume_text: str, skills=None):
    return generate_summary(resume_text, skills or [])

