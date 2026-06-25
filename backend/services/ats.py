import re
from collections import Counter


SECTION_KEYWORDS = {
    "summary": ["summary", "profile", "objective"],
    "skills": ["skills", "technical skills", "technologies"],
    "experience": ["experience", "work experience", "internship", "employment"],
    "projects": ["projects", "project experience"],
    "education": ["education", "degree", "b.tech", "bachelor", "university", "college"],
}

CONTACT_PATTERNS = [
    r"[\w.+-]+@[\w-]+\.[\w.-]+",
    r"\+?\d[\d\s().-]{8,}\d",
    r"github\.com/[A-Za-z0-9-]+",
    r"linkedin\.com/in/[A-Za-z0-9-]+",
]

IMPACT_WORDS = [
    "built",
    "developed",
    "implemented",
    "deployed",
    "optimized",
    "automated",
    "improved",
    "integrated",
    "designed",
    "created",
]

ATS_UNSAFE_HINTS = [
    "table",
    "two column",
    "2 column",
    "image",
    "graphic",
    "icon",
    "text box",
]


def _normalize_score(value):
    if isinstance(value, (list, tuple)):
        value = value[0] if value else 0
    if value <= 1:
        value *= 100
    return max(0, min(float(value), 100))


def _resume_words(resume_text):
    return set(re.findall(r"[a-zA-Z][a-zA-Z+#.-]{1,}", (resume_text or "").lower()))


def _job_keywords(matches):
    frequency = Counter()
    for match in matches or []:
        for skill in match.get("matched_skills", []) + match.get("missing_skills", []):
            if isinstance(skill, str) and skill.strip():
                frequency[skill.strip().lower()] += 3
        title = match.get("title") or ""
        for word in re.findall(r"[a-zA-Z][a-zA-Z+#.-]{2,}", title.lower()):
            frequency[word] += 1
    return [word for word, _ in frequency.most_common(25)]


def _section_score(text):
    found = 0
    missing = []
    lower = (text or "").lower()
    for section, keywords in SECTION_KEYWORDS.items():
        if any(keyword in lower for keyword in keywords):
            found += 1
        else:
            missing.append(section)
    return int((found / len(SECTION_KEYWORDS)) * 15), missing


def _contact_score(text):
    lower = text or ""
    found = sum(1 for pattern in CONTACT_PATTERNS if re.search(pattern, lower, flags=re.IGNORECASE))
    return min(found * 3, 10)


def _experience_score(text):
    lower = (text or "").lower()
    action_count = sum(1 for word in IMPACT_WORDS if word in lower)
    metrics = len(re.findall(r"\b\d+%|\b\d+\+|\b\d+x|\b\d+\s*(users|apis|projects|models|seconds|minutes)\b", lower))
    score = min(action_count * 2 + metrics * 2, 10)
    return score


def _formatting_score(text):
    lower = (text or "").lower()
    penalty = sum(2 for hint in ATS_UNSAFE_HINTS if hint in lower)
    length = len((text or "").split())
    length_penalty = 0
    if length < 120:
        length_penalty = 3
    elif length > 1200:
        length_penalty = 2
    return max(0, 10 - penalty - length_penalty)


def calculate_ats_report(matches, resume_text="", skills=None):
    skills = [skill for skill in skills or [] if isinstance(skill, str) and skill.strip()]
    text_words = _resume_words(resume_text)

    if matches:
        top_match_score = _normalize_score(matches[0].get("score", 0))
        keyword_match = int(top_match_score * 0.35)
        all_matched = {skill.lower() for match in matches[:5] for skill in match.get("matched_skills", [])}
        all_missing = {skill.lower() for match in matches[:5] for skill in match.get("missing_skills", [])}
    else:
        keyword_match = 0
        all_matched = set()
        all_missing = set()

    skill_match_ratio = len(all_matched) / max(len(all_matched | all_missing), 1)
    skill_match = int(skill_match_ratio * 20)

    job_keywords = _job_keywords(matches)
    keyword_hits = [keyword for keyword in job_keywords if keyword in text_words]
    if job_keywords:
        keyword_match = max(keyword_match, int((len(keyword_hits) / len(job_keywords)) * 35))

    section_score, missing_sections = _section_score(resume_text)
    contact_score = _contact_score(resume_text)
    experience_score = _experience_score(resume_text)
    formatting_score = _formatting_score(resume_text)

    skill_presence_score = min(len(skills) * 2, 10)
    completeness_score = min(section_score + skill_presence_score, 15)

    score = keyword_match + skill_match + completeness_score + experience_score + contact_score + formatting_score
    score = max(0, min(int(score), 100))

    feedback = []
    if all_missing:
        feedback.append(f"Add missing job keywords such as {', '.join(sorted(all_missing)[:4])}.")
    if missing_sections:
        feedback.append(f"Add clear resume sections for {', '.join(missing_sections[:3])}.")
    if contact_score < 6:
        feedback.append("Include email, phone, GitHub, and LinkedIn links.")
    if experience_score < 6:
        feedback.append("Add project or work bullets with action verbs and measurable impact.")
    if formatting_score < 8:
        feedback.append("Keep formatting simple with readable text and ATS-safe sections.")
    if not feedback:
        feedback.append("Resume is well aligned with the matched job requirements.")

    return {
        "score": score,
        "breakdown": {
            "keyword_match": keyword_match,
            "skill_match": skill_match,
            "resume_completeness": completeness_score,
            "experience_quality": experience_score,
            "education_contact": contact_score,
            "formatting": formatting_score,
        },
        "feedback": feedback,
    }


def calculate_ats_score(matches, resume_text="", skills=None):
    return calculate_ats_report(matches, resume_text, skills)["score"]
