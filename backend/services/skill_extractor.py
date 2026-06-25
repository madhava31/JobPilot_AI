import json

from services.llm_service import (
    generate_response
)


def extract_skills_ai(resume_text):

    prompt = f"""
    Extract all technical skills.

    Return ONLY JSON.

    Example:

    {{
        "skills":[
            "Python",
            "FastAPI",
            "LangGraph"
        ]
    }}

    Resume:

    {resume_text}
    """

    response = generate_response(
        prompt
    )

    try:

        response = (
            response
            .replace("```json", "")
            .replace("```", "")
        )

        data = json.loads(
            response
        )

        return data["skills"]

    except Exception:

        return []