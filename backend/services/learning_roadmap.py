import os
import requests


def _resource_for_skill(skill):
    lookup = {
        "docker": ["Docker Official Docs", "Docker for Beginners"],
        "aws": ["AWS Skill Builder", "AWS Cloud Practitioner Essentials"],
        "fastapi": ["FastAPI Docs", "Building APIs with FastAPI"],
        "langgraph": ["LangGraph Docs", "Agentic Workflow Tutorials"],
        "langchain": ["LangChain Docs", "LangChain for LLM Apps"],
        "sql": ["SQLBolt", "SQL Practice Exercises"],
        "react": ["React Docs", "React Foundations"],
        "mcp": ["MCP Docs", "Tool Calling Guide"],
    }
    return lookup.get(skill.lower(), ["Official docs", "Beginner course"])


def _brave_resources_for_skill(skill):
    brave_key = os.getenv("BRAVE_SEARCH_API_KEY")
    if not brave_key:
        return []

    try:
        response = requests.get(
            "https://api.search.brave.com/res/v1/web/search",
            headers={
                "Accept": "application/json",
                "X-Subscription-Token": brave_key,
            },
            params={
                "q": f"{skill} official documentation tutorial course",
                "count": 4,
            },
            timeout=6,
        )
    except Exception:
        return []

    if not response.ok:
        return []

    resources = []
    for item in response.json().get("web", {}).get("results", [])[:4]:
        title = item.get("title")
        url = item.get("url")
        if title and url:
            resources.append({"title": title, "url": url, "source": "Brave"})
    return resources


def _time_for_skill(skill):
    if skill.lower() in {"aws", "kubernetes", "langgraph", "langchain", "mcp"}:
        return "2 weeks"
    if skill.lower() in {"docker", "fastapi", "sql", "react"}:
        return "1 week"
    return "1-2 weeks"


def generate_learning_roadmap(skills, skill_gap):
    roadmap = []
    seen = set()
    for item in (skill_gap or [])[:5]:
        skill = item.get("skill") if isinstance(item, dict) else item
        if not isinstance(skill, str) or not skill.strip():
            continue
        cleaned = skill.strip()
        key = cleaned.lower()
        if key in seen:
            continue
        seen.add(key)
        roadmap.append({
            "skill": cleaned,
            "reason": "Commonly requested in MCP and AI engineering roles",
            "learning_resources": _resource_for_skill(cleaned),
            "resource_links": _brave_resources_for_skill(cleaned),
            "estimated_time": _time_for_skill(cleaned),
        })

    return {"roadmap": roadmap[:5]}
