"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import MCPStatus from "../../components/MCPStatus";

function groupSkills(skills: string[] = []) {
  const buckets: Record<string, string[]> = {
    Programming: [],
    "AI/ML": [],
    Frameworks: [],
    Databases: [],
    "Cloud & DevOps": [],
    Tools: [],
  };

  for (const skill of skills) {
    const key = skill.toLowerCase();
    if (["python", "java", "javascript", "typescript", "go", "c++", "c#"].includes(key)) {
      buckets.Programming.push(skill);
    } else if (
      ["machine learning", "deep learning", "tensorflow", "pytorch", "langchain", "langgraph", "llm", "rag", "nlp", "generative ai"].some(
        (item) => key.includes(item),
      )
    ) {
      buckets["AI/ML"].push(skill);
    } else if (["fastapi", "django", "flask", "react", "next.js", "nextjs", "express"].some((item) => key.includes(item))) {
      buckets.Frameworks.push(skill);
    } else if (["sql", "mysql", "postgres", "mongodb", "sqlite"].some((item) => key.includes(item))) {
      buckets.Databases.push(skill);
    } else if (["aws", "gcp", "azure", "docker", "kubernetes", "ci/cd", "github actions"].some((item) => key.includes(item))) {
      buckets["Cloud & DevOps"].push(skill);
    } else {
      buckets.Tools.push(skill);
    }
  }

  return buckets;
}

export default function ResultsPage() {
  const [result, setResult] = useState<any>(null);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    const raw = sessionStorage.getItem("jobpilot_results");
    if (raw) {
      setResult(JSON.parse(raw));
    }
    setReady(true);
  }, []);

  const skills = useMemo(() => result?.skills || [], [result]);
  const groupedSkills = useMemo(() => groupSkills(skills), [skills]);
  const roadmap = result?.learning_roadmap || result?.roadmap || [];
  const githubScore = result?.github_analysis?.github_score ?? 0;
  const atsScore = Number(result?.ats_score ?? 0);
  const atsBreakdown = result?.ats_breakdown || {};
  const atsFeedback = result?.ats_feedback || [];
  const jobFit = Number(result?.job_fit_score ?? 0);

  return (
    <main className="page stack">
      <section className="section-block results-hero">
        <div className="section-heading">
          <div>
            <div className="eyebrow">Analysis Results</div>
            <h1>Resume intelligence, ready to scan.</h1>
          </div>
          <p className="muted max-copy">
            This view mirrors the exact LangGraph and MCP outputs from your last upload.
          </p>
        </div>

        {result ? (
          <div className="metrics-grid">
            <div className="metric-tile">
              <span>ATS Score</span>
              <strong>{atsScore}</strong>
            </div>
            <div className="metric-tile">
              <span>GitHub Score</span>
              <strong>{githubScore}</strong>
            </div>
            <div className="metric-tile">
              <span>Job Fit Score</span>
              <strong>{jobFit}</strong>
            </div>
          </div>
        ) : null}
      </section>

      {result ? (
        <>
          <section className="content-grid">
            <article className="content-card wide">
              <div className="card-heading">
                <h2>AI Generated Summary</h2>
                <span className="badge">Summary</span>
              </div>
              <p className="summary-copy">{result.summary}</p>
            </article>

            <article className="content-card">
              <div className="card-heading">
                <h2>Skills</h2>
                <span className="badge">{skills.length} detected</span>
              </div>
              <div className="pill-wrap">
                {skills.map((skill: string) => (
                  <span key={skill} className="skill-pill">
                    {skill}
                  </span>
                ))}
              </div>
            </article>

            <article className="content-card">
              <div className="card-heading">
                <h2>Skill Groups</h2>
              </div>
              <div className="stack tight">
                {Object.entries(groupedSkills).map(([group, values]) => (
                  <div key={group} className="group-row">
                    <strong>{group}</strong>
                    <p>{values.length ? values.join(", ") : "None detected"}</p>
                  </div>
                ))}
              </div>
            </article>
          </section>

          <section className="content-grid">
            <article className="content-card">
              <div className="card-heading">
                <h2>ATS Breakdown</h2>
                <span className="badge">Realistic scoring</span>
              </div>
              <div className="stack tight">
                {Object.entries(atsBreakdown).map(([label, value]) => (
                  <div key={label} className="score-row">
                    <span>{label.replaceAll("_", " ")}</span>
                    <strong>{String(value)}</strong>
                  </div>
                ))}
              </div>
            </article>

            <article className="content-card">
              <div className="card-heading">
                <h2>ATS Feedback</h2>
              </div>
              <div className="stack tight">
                {atsFeedback.length ? (
                  atsFeedback.map((item: string) => (
                    <div key={item} className="group-row">
                      <p>{item}</p>
                    </div>
                  ))
                ) : (
                  <p className="muted">No ATS feedback available yet.</p>
                )}
              </div>
            </article>
          </section>

          <section className="content-grid">
            <article className="content-card">
              <div className="card-heading">
                <h2>GitHub Intelligence</h2>
              </div>
              <div className="stack tight">
                <div className="group-row">
                  <strong>Score</strong>
                  <p>{githubScore}</p>
                </div>
                <div className="group-row">
                  <strong>Top Languages</strong>
                  <p>{(result.github_analysis?.top_languages || []).join(", ") || "None available"}</p>
                </div>
                <div className="group-row">
                  <strong>Top Projects</strong>
                  <p>{(result.github_analysis?.top_projects || []).join(", ") || "None available"}</p>
                </div>
                {result.github_analysis?.score_reason ? (
                  <div className="group-row">
                    <strong>Reason</strong>
                    <p>{result.github_analysis.score_reason}</p>
                  </div>
                ) : null}
              </div>
            </article>

            <article className="content-card">
              <div className="card-heading">
                <h2>Skill Gap Analysis</h2>
              </div>
              <div className="pill-wrap">
                {(result.skill_gap || []).length ? (
                  (result.skill_gap || []).map((gap: any) => (
                    <span key={typeof gap === "string" ? gap : gap.skill} className="skill-pill danger">
                      {typeof gap === "string" ? gap : gap.skill}
                    </span>
                  ))
                ) : (
                  <p className="muted">No major gaps detected.</p>
                )}
              </div>
            </article>
          </section>

          <section className="content-grid">
            <article className="content-card wide">
              <div className="card-heading">
                <h2>Skill-Matched Jobs</h2>
                <span className="badge">Dedicated board</span>
              </div>
              <p className="muted">
                Open the focused jobs page to see roles ranked by your resume skills across multiple
                sources and locations.
              </p>
              <div className="actions">
                <Link className="btn" href="/jobs">
                  View matched jobs
                </Link>
              </div>
            </article>
          </section>

          <section className="content-grid">
            <article className="content-card wide">
              <div className="card-heading">
                <h2>Learning Roadmap</h2>
                <span className="badge">Brave resources</span>
              </div>
              <div className="roadmap-list">
                {roadmap.slice(0, 5).map((item: any, index: number) => (
                  <div key={item.skill || index} className="roadmap-item">
                    <div className="roadmap-week">0{index + 1}</div>
                    <div>
                      <strong>{item.skill}</strong>
                      <p>{item.reason}</p>
                      {Array.isArray(item.resource_links) && item.resource_links.length ? (
                        <div className="resource-list">
                          {item.resource_links.slice(0, 2).map((resource: any) => (
                            <a key={resource.url} href={resource.url} target="_blank" rel="noreferrer">
                              {resource.title}
                            </a>
                          ))}
                        </div>
                      ) : null}
                    </div>
                  </div>
                ))}
              </div>
            </article>
            <MCPStatus />
          </section>
        </>
      ) : (
        <section className="content-card empty-state">
          <div className="eyebrow">No analysis yet</div>
          <h2>Run an upload first to populate the results.</h2>
          <p className="muted">The Results page will show the latest resume analysis after upload.</p>
          <a className="btn" href="/upload">
            Go to Upload
          </a>
        </section>
      )}
      {ready && !result ? <p className="muted centered-note">Direct navigation is safe and shows this empty state.</p> : null}
    </main>
  );
}
