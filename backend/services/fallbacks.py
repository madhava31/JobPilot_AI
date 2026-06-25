import re


COMMON_SKILLS = [
    "Python",
    "FastAPI",
    "Django",
    "Flask",
    "LangGraph",
    "LangChain",
    "Docker",
    "Kubernetes",
    "AWS",
    "Azure",
    "GCP",
    "SQL",
    "PostgreSQL",
    "MySQL",
    "MongoDB",
    "Git",
    "GitHub",
    "JavaScript",
    "TypeScript",
    "React",
    "Node.js",
    "Pandas",
    "NumPy",
    "PyTorch",
    "TensorFlow",
    "Machine Learning",
    "REST",
    "APIs",
]


ROADMAP_REASON_MAP = {
    "Docker": "Required in many matching jobs",
    "AWS": "Important cloud skill",
    "Azure": "Valuable cloud platform for enterprise roles",
    "GCP": "Useful cloud platform for modern engineering teams",
    "Kubernetes": "Helps with deployment and scaling",
    "FastAPI": "Core backend framework for API roles",
    "LangGraph": "Useful for LLM workflow orchestration",
    "LangChain": "Common for GenAI application development",
    "SQL": "Needed for data access and analytics",
    "PostgreSQL": "Widely used production database",
    "MongoDB": "Useful NoSQL skill for product teams",
    "Git": "Essential collaboration and version control skill",
}


def extract_skills_fallback(resume_text: str):
    text = resume_text.lower()
    skills = []

    for skill in COMMON_SKILLS:
        if skill.lower() in text:
            skills.append(skill)

    return skills


def generate_summary_fallback(resume_text: str):
    skills = extract_skills_fallback(resume_text)

    if skills:
        primary_skills = ", ".join(skills[:4])
        bullets = [
            f"- Experienced in {primary_skills} and related technical tools.",
            "- Built projects involving APIs, automation, and application development.",
            "- Familiar with production-oriented software workflows and problem solving.",
            "- Focused on creating practical, scalable, and job-ready solutions.",
        ]
        return "\n".join(bullets)

    return "\n".join([
        "- Strong technical foundation with hands-on project experience.",
        "- Comfortable working on APIs, software tooling, and automation tasks.",
        "- Focused on learning modern development practices and AI workflows.",
        "- Interested in building practical, production-ready applications.",
    ])


def analyze_resume_fallback(resume_text: str):
    return {
        "skills": extract_skills_fallback(resume_text),
        "summary": generate_summary_fallback(resume_text)
    }


def generate_learning_roadmap_fallback(skills, skill_gap):
    roadmap = []
    for skill in skill_gap[:5]:
        roadmap.append({
            "skill": skill,
            "reason": ROADMAP_REASON_MAP.get(skill, "Valuable for matching more jobs")
        })

    if not roadmap:
        for skill in skills[:5]:
            roadmap.append({
                "skill": skill,
                "reason": "Strengthen this skill for broader job fit"
            })

    return {"roadmap": roadmap[:5]}


def generate_ai_recommendations_fallback(skills, matches, skill_gap):
    recommendations = []

    top_gap = skill_gap[:3]
    if top_gap:
        recommendations.append(
            f"Prioritize closing these skill gaps next: {', '.join(top_gap)}."
        )

    if skills:
        recommendations.append(
            f"Highlight hands-on projects that showcase {', '.join(skills[:4])}."
        )

    if matches:
        best_match = matches[0]
        recommendations.append(
            f"Tailor your resume toward roles similar to {best_match.get('title', 'your top match')} at {best_match.get('company', 'target companies')}."
        )

    recommendations.append(
        "Add one deployment-focused project to demonstrate production readiness."
    )
    recommendations.append(
        "Prepare concise interview stories around impact, teamwork, and debugging."
    )

    return {"recommendations": recommendations[:5]}
