from services.job_skill_extractor import extract_job_skills


AI_ROLE_KEYWORDS = [
    "AI",
    "Machine Learning",
    "ML",
    "LLM",
    "Generative AI",
    "Data Scientist",
    "Python",
    "Backend",
    "Software Engineer",
    "Data Engineer",
    "NLP",
]


def _is_relevant_title(title):
    title_text = (title or "").lower()
    return any(keyword.lower() in title_text for keyword in AI_ROLE_KEYWORDS)


def match_jobs(skills, jobs):
    results = []

    user_skills = {
        skill.strip().lower()
        for skill in skills
        if isinstance(skill, str) and skill.strip()
    }

    for job in jobs:
        title = job.get("title")
        if not _is_relevant_title(title):
            continue

        job_text = " ".join(
            [
                str(job.get("title") or ""),
                str(job.get("company") or ""),
                str(job.get("description") or ""),
            ]
        )
        job_skills = extract_job_skills(job_text)

        # Skip overly generic postings so a single shared keyword does not dominate ranking.
        if not job_skills:
            continue

        matched_skills = []
        missing_skills = []

        for skill in job_skills:
            if skill.lower() in user_skills:
                matched_skills.append(skill)
            else:
                missing_skills.append(skill)

        if not matched_skills:
            continue

        score = 0.0
        if job_skills:
            coverage = len(matched_skills) / len(job_skills)
            richness_bonus = min(len(job_skills), 8) / 8
            resume_overlap = len(matched_skills) / max(len(user_skills), 1)
            score = (coverage * 0.62) + (resume_overlap * 0.25) + (richness_bonus * 0.13)

        title_bonus = 1.0
        if not _is_relevant_title(title):
            title_bonus = 0.7
        if title and any(keyword.lower() in title.lower() for keyword in AI_ROLE_KEYWORDS):
            title_bonus = 1.1

        score *= title_bonus

        results.append({
            "title": title,
            "company": job.get("company"),
            "score": max(1, min(int(score * 100), 100)),
            "match_score": max(1, min(int(score * 100), 100)),
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "url": job.get("url"),
            "source": job.get("source"),
            "location": job.get("location"),
            "posted_at": job.get("posted_at"),
            "description": job.get("description"),
        })

    return sorted(
        results,
        key=lambda x: (x["score"], len(x["matched_skills"]), -len(x["missing_skills"])),
        reverse=True
    )


def calculate_matches(user_skills, jobs):
    return match_jobs(user_skills, jobs)


def calculate_job_fit_score(matches):
    if not matches:
        return 0

    top_matches = matches[:3]
    top_score = top_matches[0].get("score", 0)
    average_score = sum(match.get("score", 0) for match in top_matches) / len(top_matches)
    matched_depth = min(
        sum(len(match.get("matched_skills", [])) for match in top_matches) * 4,
        20,
    )
    return max(0, min(int((top_score * 0.55) + (average_score * 0.3) + matched_depth), 100))
