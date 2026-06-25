import os
import re
from collections import Counter
from datetime import datetime, timezone
from time import perf_counter
import requests

from mcp.clients.apify_client import search_jobs_with_apify_mcp
from services.job_search import build_search_query, search_global_jobs


def _log_call(name, fn, *args, **kwargs):
    print(f"[MCP] {name} called")
    start = perf_counter()
    result = fn(*args, **kwargs)
    elapsed = perf_counter() - start
    print(f"[MCP] {name} took {elapsed:.2f}s")
    return result


def extract_github_username(resume_text: str):
    if not resume_text:
        return None
    match = re.search(r"https?://(?:www\.)?github\.com/([A-Za-z0-9-]+)", resume_text, flags=re.IGNORECASE)
    if match:
        return match.group(1)
    match = re.search(r"github\.com/([A-Za-z0-9-]+)", resume_text, flags=re.IGNORECASE)
    if match:
        return match.group(1)
    return None


def _github_headers():
    headers = {"Accept": "application/vnd.github+json"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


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


def _infer_from_skills(skills):
    normalized = {str(skill).lower() for skill in skills or [] if isinstance(skill, str)}
    top_languages = []
    if "python" in normalized:
        top_languages.append("Python")
    if normalized & {"typescript", "javascript", "react"}:
        top_languages.append("TypeScript")
    if "java" in normalized:
        top_languages.append("Java")
    if "sql" in normalized:
        top_languages.append("SQL")
    if not top_languages:
        top_languages = ["Python"]
    ai_bonus = 10 if normalized & {"langgraph", "langchain", "machine learning", "python", "fastapi"} else 0
    return {
        "github_score": min(100, 35 + len(normalized) * 4 + ai_bonus),
        "top_languages": top_languages[:3],
        "top_projects": [
            "Open Source Swarm" if "langgraph" in normalized else "AI Career Portfolio",
        ],
        "repo_count": 0,
        "score_reason": "Estimated from resume skills because no GitHub profile was found.",
    }


def call_github_analysis(resume_text, skills):
    username = extract_github_username(resume_text)
    if not username:
        return _infer_from_skills(skills)

    def _fetch():
        repos = []
        try:
            response = requests.get(
                f"https://api.github.com/users/{username}/repos",
                headers=_github_headers(),
                params={"per_page": 100, "sort": "updated"},
                timeout=10,
            )
            if response.ok:
                repos = response.json()
        except Exception:
            repos = []

        if not repos:
            return _infer_from_skills(skills)

        language_counts = Counter()
        top_repo = None
        top_score = -1
        total_stars = 0
        total_forks = 0
        recent_repos = 0
        now = datetime.now(timezone.utc)
        for repo in repos:
            lang = repo.get("language")
            if lang:
                language_counts[lang] += 1
            stars = repo.get("stargazers_count") or 0
            forks = repo.get("forks_count") or 0
            total_stars += stars
            total_forks += forks
            pushed_at = repo.get("pushed_at")
            if pushed_at:
                try:
                    pushed = datetime.fromisoformat(pushed_at.replace("Z", "+00:00"))
                    if (now - pushed).days <= 365:
                        recent_repos += 1
                except Exception:
                    pass
            score = stars * 2 + forks + (5 if repo.get("description") else 0)
            if score > top_score:
                top_score = score
                top_repo = repo

        top_languages = [name for name, _ in language_counts.most_common(3)]
        if not top_languages:
            top_languages = ["Python"]

        normalized_skills = {str(skill).lower() for skill in skills or [] if isinstance(skill, str)}
        language_skill_overlap = len({lang.lower() for lang in top_languages} & normalized_skills)
        repo_score = min(len(repos) * 2, 24)
        language_score = min(len(language_counts) * 4, 16)
        activity_score = min(recent_repos * 3, 18)
        popularity_score = min(total_stars * 2 + total_forks, 22)
        overlap_score = min(language_skill_overlap * 5, 10)
        github_score = 20 + repo_score + language_score + activity_score + popularity_score + overlap_score

        return {
            "github_score": max(1, min(100, int(github_score))),
            "top_languages": top_languages,
            "top_projects": [(top_repo or {}).get("name", "Open Source Project")],
            "repo_count": len(repos),
            "recent_repos": recent_repos,
            "total_stars": total_stars,
            "total_forks": total_forks,
            "score_reason": "Weighted by repositories, language diversity, recency, stars, forks, and resume overlap.",
        }

    return _log_call("github_analysis", _fetch)


def call_job_search(skills, target_roles=None):
    query = build_search_query(skills)
    role_names = [item.get("role") for item in (target_roles or []) if isinstance(item, dict) and item.get("role")]
    if role_names:
        query = f"{role_names[0]} {query}".strip()

    brave_key = os.getenv("BRAVE_SEARCH_API_KEY")

    def _search():
        results = []
        results.extend(search_jobs_with_apify_mcp(query))

        if brave_key:
            brave_queries = [
                f'{query} jobs worldwide',
                f'{query} site:greenhouse.io jobs',
                f'{query} site:lever.co jobs',
                f'{query} site:wellfound.com jobs OR site:workable.com jobs',
            ]
            for brave_query in brave_queries:
                try:
                    response = requests.get(
                        "https://api.search.brave.com/res/v1/web/search",
                        headers={
                            "Accept": "application/json",
                            "X-Subscription-Token": brave_key,
                        },
                        params={"q": brave_query, "count": 8},
                        timeout=8,
                    )
                    if response.ok:
                        payload = response.json()
                        for item in payload.get("web", {}).get("results", [])[:8]:
                            results.append({
                                "title": item.get("title"),
                                "company": item.get("profile", {}).get("name") or item.get("title"),
                                "description": item.get("description", ""),
                                "url": item.get("url"),
                                "location": "Global",
                                "source": "Brave",
                            })
                except Exception:
                    continue

        results.extend(search_global_jobs(query))
        return _dedupe_jobs(results)

    jobs = _log_call("job_search", _search)
    return {"query": query, "jobs": jobs}


def local_health():
    return {"status": "healthy"}


def remote_health():
    return {"status": "healthy"}
