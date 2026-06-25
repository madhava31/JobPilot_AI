import re


SKILL_CATALOG = [
    "Python",
    "Java",
    "JavaScript",
    "TypeScript",
    "React",
    "Node.js",
    "FastAPI",
    "Django",
    "Flask",
    "Docker",
    "Kubernetes",
    "AWS",
    "Azure",
    "GCP",
    "SQL",
    "MongoDB",
    "PostgreSQL",
    "Redis",
    "LangChain",
    "LangGraph",
    "TensorFlow",
    "PyTorch",
    "Machine Learning",
    "REST",
    "Git",
    "GitHub",
]


def extract_job_skills(description):
    if not description:
        return []

    text = str(description)
    matched = []
    seen = set()

    for skill in SKILL_CATALOG:
        pattern = re.escape(skill)
        if re.search(pattern, text, flags=re.IGNORECASE):
            key = skill.lower()
            if key not in seen:
                seen.add(key)
                matched.append(skill)

    return matched
