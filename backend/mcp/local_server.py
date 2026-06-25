from time import perf_counter

from mcp.tools.ats_tool import run as ats_run
from mcp.tools.extract_skills_tool import run as extract_skills_run
from mcp.tools.roadmap_tool import run as roadmap_run
from mcp.tools.skill_gap_tool import run as skill_gap_analysis_run
from mcp.tools.summary_tool import run as summary_run


try:
    from mcp.server.fastmcp import FastMCP
except Exception:  # pragma: no cover
    class FastMCP:  # type: ignore
        def __init__(self, name):
            self.name = name
            self._tools = {}

        def tool(self, name=None):
            def decorator(func):
                self._tools[name or func.__name__] = func
                return func

            return decorator


mcp = FastMCP("jobpilot-local")


def _log_tool(name, fn, *args, **kwargs):
    print(f"[MCP] {name} called")
    start = perf_counter()
    result = fn(*args, **kwargs)
    elapsed = perf_counter() - start
    print(f"[MCP] {name} took {elapsed:.2f}s")
    return result


@mcp.tool()
def extract_skills(resume_text: str):
    return _log_tool("extract_skills", extract_skills_run, resume_text)


@mcp.tool(name="generate_summary")
def generate_summary_tool(resume_text: str, skills=None):
    return _log_tool("generate_summary", summary_run, resume_text, skills or [])


@mcp.tool(name="calculate_ats")
def calculate_ats(skills, jobs, resume_text: str = ""):
    return _log_tool("calculate_ats", ats_run, skills, jobs, resume_text)


@mcp.tool(name="skill_gap_analysis")
def skill_gap_analysis(skills, jobs):
    return _log_tool("skill_gap_analysis", skill_gap_analysis_run, skills, jobs)


@mcp.tool(name="generate_roadmap")
def generate_roadmap(skills, skill_gap):
    return _log_tool("generate_roadmap", roadmap_run, skills, skill_gap)
