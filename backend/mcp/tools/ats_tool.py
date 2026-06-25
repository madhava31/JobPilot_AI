from services.ats import calculate_ats_report
from services.matcher import calculate_matches


def run(skills, jobs, resume_text=""):
    matches = calculate_matches(skills, jobs)
    return calculate_ats_report(matches, resume_text, skills)
