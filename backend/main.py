import asyncio
import os
import sys
from time import perf_counter

from fastapi import Body, FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware

BASE_DIR = os.path.dirname(__file__)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from graph.workflow import graph
from mcp.clients.remote_client import local_health, remote_health
from services.cache import get_cached_resume_result, hash_text, set_cached_resume_result
from services.job_recommendations import get_skill_matched_jobs
from services.matcher import calculate_job_fit_score, calculate_matches
from services.resume_analysis import analyze_resume_ai
from services.resume_parser import extract_resume_text
from services.fallbacks import analyze_resume_fallback

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

LLM_TIMEOUT_SECONDS = float(os.getenv("LLM_TIMEOUT_SECONDS", "5"))
UPLOAD_DIR = "uploads"

os.makedirs(UPLOAD_DIR, exist_ok=True)


def _build_response(result):
    matches = calculate_matches(result.get("skills", []), result.get("live_jobs", []))
    return {
        "skills": result.get("skills", []),
        "github_analysis": result.get("github_analysis", {}),
        "summary": result.get("summary", ""),
        "ats_score": result.get("ats_score", 0),
        "ats_breakdown": result.get("ats_breakdown", {}),
        "ats_feedback": result.get("ats_feedback", []),
        "job_fit_score": calculate_job_fit_score(matches),
        "live_jobs": result.get("live_jobs", []),
        "skill_gap": result.get("skill_gap", []),
        "learning_roadmap": result.get("roadmap", []),
    }


@app.get("/")
def home():
    return {"message": "CareerCopilot AI Running"}


@app.get("/mcp/tools")
def mcp_tools():
    return {
        "tools": [
            "extract_skills",
            "generate_summary",
            "calculate_ats",
            "skill_gap_analysis",
            "generate_roadmap",
        ],
    }


@app.get("/mcp/local/health")
def mcp_local_health():
    return local_health()


@app.get("/mcp/remote/health")
def mcp_remote_health():
    return remote_health()


@app.post("/jobs/match")
def match_resume_jobs(payload: dict = Body(...)):
    return get_skill_matched_jobs(
        payload.get("skills", []),
        limit=payload.get("limit", 6),
        offset=payload.get("offset", 0),
    )


@app.post("/analyze")
async def analyze_resume(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as f:
        f.write(await file.read())

    resume_text = extract_resume_text(file_path)
    resume_hash = hash_text(resume_text)
    cached_result = get_cached_resume_result(resume_hash)

    if cached_result:
        print("[info] Cache hit for resume; skipping LLM extraction")
        return _build_response(cached_result)

    loop = asyncio.get_running_loop()
    resume_ai_task = loop.run_in_executor(None, analyze_resume_ai, resume_text)

    try:
        start_llm = perf_counter()
        resume_ai_result = await asyncio.wait_for(resume_ai_task, timeout=LLM_TIMEOUT_SECONDS)
        llm_time = perf_counter() - start_llm
        print(f"[info] LLM call completed in {llm_time:.2f}s")
    except asyncio.TimeoutError:
        try:
            resume_ai_task.cancel()
        except Exception:
            pass
        print("[warning] LLM call timed out; using fallback results")
        resume_ai_result = analyze_resume_fallback(resume_text)
    except Exception as exc:
        print(f"[warning] LLM call failed: {exc}; using fallback results")
        resume_ai_result = analyze_resume_fallback(resume_text)

    skills = resume_ai_result.get("skills", [])
    summary = resume_ai_result.get("summary", "")

    start_graph = perf_counter()
    result = graph.invoke(
        {
            "resume_text": resume_text,
            "skills": skills or [],
            "github_analysis": {},
            "summary": summary or "",
            "live_jobs": [],
            "skill_gap": [],
            "roadmap": [],
            "ats_score": 0,
            "ats_breakdown": {},
            "ats_feedback": [],
        }
    )
    graph_time = perf_counter() - start_graph
    print(f"[info] Graph.invoke completed in {graph_time:.2f}s")

    set_cached_resume_result(resume_hash, _build_response(result))
    return _build_response(result)
