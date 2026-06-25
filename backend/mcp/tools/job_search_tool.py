from bs4 import BeautifulSoup
import requests

from services.utils import timed


def _clean_html(value):
    return BeautifulSoup(value or "", "html.parser").get_text(" ", strip=True)


def _dedupe(jobs):
    deduped = []
    seen = set()
    for job in jobs:
        key = (
            (job.get("url") or "").strip().lower()
            or f"{job.get('title', '').strip().lower()}::{job.get('company', '').strip().lower()}"
        )
        if not key or key in seen:
            continue
        seen.add(key)
        deduped.append(job)
    return deduped


@timed()
def search_jobs(query="AI Engineer"):
    url = "https://remotive.com/api/remote-jobs"

    try:
        response = requests.get(
            url,
            params={"search": query},
            timeout=8
        )
    except Exception:
        return []

    if not response.ok:
        return []

    jobs = []
    for job in response.json().get("jobs", [])[:20]:
        jobs.append(
            {
                "title": (job.get("title") or "Untitled role").strip(),
                "company": (job.get("company_name") or "Unknown company").strip(),
                "description": _clean_html(job.get("description", "")),
                "location": (job.get("candidate_required_location") or job.get("location") or "").strip(),
                "url": (job.get("url") or job.get("application_url") or "").strip(),
                "posted_at": (job.get("publication_date") or job.get("created_at") or "").strip(),
                "source": "Remotive",
            }
        )

    return jobs


def search_arbeitnow_jobs(query="AI Engineer"):
    try:
        response = requests.get("https://www.arbeitnow.com/api/job-board-api", timeout=8)
    except Exception:
        return []

    if not response.ok:
        return []

    terms = [part.lower() for part in str(query).split() if len(part) > 2]
    jobs = []
    for item in response.json().get("data", [])[:80]:
        text = " ".join(
            [
                str(item.get("title") or ""),
                str(item.get("company_name") or ""),
                _clean_html(item.get("description") or ""),
            ]
        ).lower()
        if terms and not any(term in text for term in terms[:8]):
            continue
        jobs.append(
            {
                "title": (item.get("title") or "Untitled role").strip(),
                "company": (item.get("company_name") or "Unknown company").strip(),
                "description": _clean_html(item.get("description") or ""),
                "location": (", ".join(item.get("locations") or []) or "Global").strip(),
                "url": (item.get("url") or "").strip(),
                "posted_at": str(item.get("created_at") or "").strip(),
                "source": "Arbeitnow",
            }
        )
        if len(jobs) >= 20:
            break
    return jobs


def search_remoteok_jobs(query="AI Engineer"):
    try:
        response = requests.get(
            "https://remoteok.com/api",
            headers={"User-Agent": "JobPilotAI/1.0"},
            timeout=8,
        )
    except Exception:
        return []

    if not response.ok:
        return []

    terms = [part.lower() for part in str(query).split() if len(part) > 2]
    jobs = []
    payload = response.json()
    for item in payload[1:80] if isinstance(payload, list) else []:
        text = " ".join(
            [
                str(item.get("position") or ""),
                str(item.get("company") or ""),
                str(item.get("description") or ""),
                " ".join(item.get("tags") or []),
            ]
        ).lower()
        if terms and not any(term in text for term in terms[:8]):
            continue
        jobs.append(
            {
                "title": (item.get("position") or "Untitled role").strip(),
                "company": (item.get("company") or "Unknown company").strip(),
                "description": _clean_html(item.get("description") or " ".join(item.get("tags") or [])),
                "location": (item.get("location") or "Global").strip(),
                "url": (item.get("url") or "").strip(),
                "posted_at": (item.get("date") or "").strip(),
                "source": "RemoteOK",
            }
        )
        if len(jobs) >= 20:
            break
    return jobs


def run(query="AI Engineer"):
    jobs = []
    jobs.extend(search_jobs(query))
    jobs.extend(search_arbeitnow_jobs(query))
    jobs.extend(search_remoteok_jobs(query))
    return _dedupe(jobs)
