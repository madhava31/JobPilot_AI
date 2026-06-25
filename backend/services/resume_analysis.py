import json

from services.fallbacks import analyze_resume_fallback
from services.llm_service import generate_response_reasoning_off
from services.resume_summary import generate_summary


def analyze_resume_ai(resume_text):
    prompt = f"""
    You are an expert resume analyst.

    Extract the candidate's technical skills only.

    Return ONLY valid JSON with this exact structure:
    {{
      "skills": ["Python", "FastAPI", "LangGraph"]
    }}

    Rules for skills:
    1. Return only distinct technical skills.
    2. Prioritize programming, frameworks, cloud, data, AI/ML, APIs, and tooling.

    Resume:

    {resume_text}
    """

    try:
        response = generate_response_reasoning_off(prompt)
        response = response.replace("```json", "").replace("```", "")
        data = json.loads(response)

        skills = data.get("skills", [])
        if not isinstance(skills, list):
            skills = []

        return {
            "skills": skills,
            "summary": generate_summary(resume_text, skills),
        }

    except Exception:
        fallback = analyze_resume_fallback(resume_text)
        fallback["summary"] = generate_summary(resume_text, fallback.get("skills", []))
        return fallback
