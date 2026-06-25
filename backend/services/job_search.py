def build_search_query(skills):
    if not skills:
        return "AI Engineer"

    normalized = [skill.strip() for skill in skills if isinstance(skill, str) and skill.strip()]
    normalized_lower = [skill.lower() for skill in normalized]
    query_terms = []

    ai_signals = {"langgraph", "langchain", "mcp", "agentic ai", "rag", "llm", "generative ai"}
    ml_signals = {"machine learning", "tensorflow", "pytorch", "ml"}
    backend_signals = {"fastapi", "django", "flask", "api", "backend"}
    data_signals = {"data science", "sql", "pandas", "numpy", "data engineer"}

    if ai_signals & set(normalized_lower):
        query_terms.extend(["Generative AI Engineer", "LangGraph", "LangChain", "LLM"])
    if ml_signals & set(normalized_lower):
        query_terms.extend(["Machine Learning Engineer", "Machine Learning"])
    if backend_signals & set(normalized_lower):
        query_terms.extend(["Backend Engineer", "Python", "FastAPI"])
    if data_signals & set(normalized_lower):
        query_terms.extend(["Data Scientist", "SQL", "Python"])

    priority_keywords = [
        "python",
        "fastapi",
        "langgraph",
        "langchain",
        "machine learning",
        "llm",
        "rag",
        "mcp",
        "docker",
        "aws",
        "sql",
        "pandas",
        "tensorflow",
        "pytorch",
        "react",
        "typescript",
        "javascript",
    ]
    for keyword in priority_keywords:
        if keyword in normalized_lower:
            query_terms.append(normalized[normalized_lower.index(keyword)])

    if "python" in normalized_lower:
        query_terms.append("Python")

    if not query_terms:
        query_terms = [normalized[0], "Engineer"] if normalized else ["AI Engineer"]

    seen = set()
    deduped = []
    for term in query_terms:
        cleaned = str(term).strip()
        if not cleaned:
            continue
        key = cleaned.lower()
        if key in seen:
            continue
        seen.add(key)
        deduped.append(cleaned)

    return " ".join(deduped[:6])
