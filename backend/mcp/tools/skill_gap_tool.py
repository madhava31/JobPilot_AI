from services.skill_gap import analyze_skill_gap
from services.matcher import calculate_matches


def run(skills, jobs):
    matches = calculate_matches(skills, jobs)
    return analyze_skill_gap(skills, matches)
