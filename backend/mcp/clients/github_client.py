from mcp.clients.remote_client import call_github_analysis


def get_repositories(resume_text, skills):
    return call_github_analysis(resume_text, skills)


def get_languages(resume_text, skills):
    return call_github_analysis(resume_text, skills).get("top_languages", [])


def get_stars(resume_text, skills):
    return call_github_analysis(resume_text, skills).get("github_score", 0)


def get_project_names(resume_text, skills):
    return call_github_analysis(resume_text, skills).get("top_projects", [])

