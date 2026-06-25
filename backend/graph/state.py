from typing import TypedDict


class JobState(TypedDict):

    resume_text: str

    skills: list

    summary: str
    ats_score: int
    ats_breakdown: dict
    ats_feedback: list
    github_analysis: dict
    live_jobs: list
    skill_gap: list
    roadmap: list
