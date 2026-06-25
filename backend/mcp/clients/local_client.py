from time import perf_counter

from mcp.local_server import (
    calculate_ats,
    extract_skills,
    generate_roadmap,
    generate_summary_tool,
    skill_gap_analysis,
)


LOCAL_TOOLS = {
    "extract_skills": extract_skills,
    "generate_summary": generate_summary_tool,
    "calculate_ats": calculate_ats,
    "skill_gap_analysis": skill_gap_analysis,
    "generate_roadmap": generate_roadmap,
}


def _log_call(name, fn, *args, **kwargs):
    print(f"[MCP] {name} called")
    start = perf_counter()
    result = fn(*args, **kwargs)
    elapsed = perf_counter() - start
    print(f"[MCP] {name} took {elapsed:.2f}s")
    return result


def call_tool(tool_name, *args, **kwargs):
    if tool_name not in LOCAL_TOOLS:
        raise KeyError(f"Unknown local tool: {tool_name}")
    return _log_call(tool_name, LOCAL_TOOLS[tool_name], *args, **kwargs)


def list_tools():
    return list(LOCAL_TOOLS.keys())


def health():
    return {"status": "healthy", "tools": list_tools()}


# Backward-compatible helpers used by the current graph wiring.
def call_extract_skills(resume_text):
    return call_tool("extract_skills", resume_text)


def call_summary(resume_text, skills=None):
    return call_tool("generate_summary", resume_text, skills or [])


def call_ats(skills, jobs, resume_text=""):
    return call_tool("calculate_ats", skills, jobs, resume_text)


def call_skill_gap(skills, jobs):
    return call_tool("skill_gap_analysis", skills, jobs)


def call_roadmap(skills, skill_gap):
    return call_tool("generate_roadmap", skills, skill_gap)
