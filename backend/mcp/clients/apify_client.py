import json
import os

import requests


def _candidate_payloads(query: str):
    max_items = int(os.getenv("APIFY_MAX_JOBS", "10"))
    return [
        {"searchQueries": [query], "maxItems": max_items},
        {"queries": [query], "maxItems": max_items},
        {"keywords": query, "maxItems": max_items},
        {"query": query, "maxItems": max_items},
        {"search": query, "maxItems": max_items},
    ]


def _normalize_items(items):
    jobs = []
    for item in items or []:
        if not isinstance(item, dict):
            continue
        title = item.get("title") or item.get("jobTitle") or item.get("position") or item.get("name")
        company = item.get("company") or item.get("companyName") or item.get("orgName") or item.get("hiringOrganization")
        url = (
            item.get("url")
            or item.get("jobUrl")
            or item.get("link")
            or item.get("applyUrl")
            or item.get("externalApplyUrl")
            or item.get("linkedinUrl")
        )
        jobs.append(
            {
                "title": str(title or "Untitled role").strip(),
                "company": str(company or "Unknown company").strip(),
                "description": str(item.get("description") or item.get("jobDescription") or item.get("text") or "").strip(),
                "location": str(item.get("location") or item.get("jobLocation") or "").strip(),
                "url": str(url or "").strip(),
                "posted_at": str(item.get("postedAt") or item.get("publishedAt") or item.get("date") or "").strip(),
                "source": "Apify MCP",
            }
        )
    return jobs


def _fetch_apify_dataset_items(dataset_id: str):
    token = os.getenv("APIFY_TOKEN")
    if not token or not dataset_id:
        return []

    response = requests.get(
        f"https://api.apify.com/v2/datasets/{dataset_id}/items",
        params={
            "token": token,
            "clean": "true",
            "format": "json",
            "limit": 10,
        },
        timeout=15,
    )
    if not response.ok:
        return []

    try:
        payload = response.json()
    except Exception:
        return []

    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        return payload.get("items", []) or []
    return []


def _search_via_apify_actor(query: str):
    actor_id = os.getenv("APIFY_JOBS_ACTOR_ID")
    token = os.getenv("APIFY_TOKEN")
    if not actor_id or not token:
        return []

    payloads = []
    explicit_payload = os.getenv("APIFY_JOB_SEARCH_INPUT")
    if explicit_payload:
        try:
            payloads.append(json.loads(explicit_payload))
        except Exception:
            pass
    payloads.extend(_candidate_payloads(query))

    for payload in payloads:
        try:
            response = requests.post(
                f"https://api.apify.com/v2/acts/{actor_id}/runs",
                params={
                    "token": token,
                    "waitForFinish": 20,
                },
                json=payload,
                timeout=20,
            )
            if not response.ok:
                continue

            data = response.json().get("data", {})
            dataset_id = data.get("defaultDatasetId")
            if not dataset_id:
                continue

            items = _fetch_apify_dataset_items(dataset_id)
            jobs = _normalize_items(items)
            if jobs:
                return jobs
        except Exception:
            continue

    return []


def _search_via_mcp(query):
    return _search_via_apify_actor(query)


def search_jobs_with_apify_mcp(query):
    return _search_via_mcp(query)
