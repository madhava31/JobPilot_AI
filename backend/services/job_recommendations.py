from mcp.clients.remote_client import call_job_search
from services.matcher import calculate_job_fit_score, calculate_matches


def _dedupe_jobs(jobs):
    deduped = []
    seen = set()
    for job in jobs or []:
        if not isinstance(job, dict):
            continue
        key = (
            (job.get("url") or "").strip().lower()
            or f"{job.get('title', '').strip().lower()}::{job.get('company', '').strip().lower()}"
        )
        if not key or key in seen:
            continue
        seen.add(key)
        deduped.append(job)
    return deduped


def get_skill_matched_jobs(skills, limit=6, offset=0):
    clean_skills = [skill.strip() for skill in skills or [] if isinstance(skill, str) and skill.strip()]
    if not clean_skills:
        return {
            "jobs": [],
            "total": 0,
            "has_more": False,
            "job_fit_score": 0,
            "query": "",
        }

    search_result = call_job_search(clean_skills)
    raw_jobs = _dedupe_jobs(search_result.get("jobs", []))
    matches = calculate_matches(clean_skills, raw_jobs)
    total = len(matches)
    start = max(int(offset or 0), 0)
    size = max(int(limit or 6), 1)
    page = matches[start:start + size]

    return {
        "jobs": page,
        "total": total,
        "has_more": start + size < total,
        "job_fit_score": calculate_job_fit_score(matches),
        "query": search_result.get("query", ""),
    }
