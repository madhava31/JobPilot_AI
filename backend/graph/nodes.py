from mcp.clients.github_client import get_repositories
from mcp.clients.local_client import call_ats, call_extract_skills, call_roadmap, call_skill_gap, call_summary
from services.utils import timed
from mcp.tools import job_search_tool
from services.job_search import build_search_query


@timed("mcp.resume_mcp")
def resume_mcp_node(state):
    skills = state.get("skills") or call_extract_skills(state["resume_text"])
    summary = state.get("summary") or call_summary(state["resume_text"], skills)
    return {
        "skills": skills,
        "summary": summary,
    }


@timed("mcp.github_mcp")
def github_mcp_node(state):
    github_analysis = get_repositories(state.get("resume_text", ""), state.get("skills", []))
    return {"github_analysis": github_analysis}


@timed("mcp.job_mcp")
def job_mcp_node(state):
    search_query = build_search_query(state.get("skills", []))
    return {
        "live_jobs": job_search_tool.run(search_query),
    }


@timed("mcp.career_mcp")
def career_mcp_node(state):
    skills = state.get("skills", [])
    live_jobs = state.get("live_jobs", [])
    skill_gap_result = call_skill_gap(skills, live_jobs)
    ats_report = call_ats(skills, live_jobs, state.get("resume_text", ""))
    roadmap = call_roadmap(skills, skill_gap_result.get("skill_gap", []))
    return {
        "ats_score": ats_report.get("score", 0) if isinstance(ats_report, dict) else ats_report,
        "ats_breakdown": ats_report.get("breakdown", {}) if isinstance(ats_report, dict) else {},
        "ats_feedback": ats_report.get("feedback", []) if isinstance(ats_report, dict) else [],
        "skill_gap": skill_gap_result.get("skill_gap", []),
        "roadmap": roadmap.get("roadmap", []),
    }
