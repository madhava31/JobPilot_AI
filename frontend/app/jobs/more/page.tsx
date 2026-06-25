"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { matchJobs } from "../../../lib/api";

export default function MoreJobsPage() {
  const [analysis, setAnalysis] = useState<any>(null);
  const [payload, setPayload] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const raw = sessionStorage.getItem("jobpilot_results");
    if (!raw) return;
    const parsed = JSON.parse(raw);
    setAnalysis(parsed);
    setLoading(true);
    matchJobs(parsed.skills || [], 30, 0)
      .then(setPayload)
      .catch((err) => setError(err?.message || "Could not load more jobs"))
      .finally(() => setLoading(false));
  }, []);

  const jobs = payload?.jobs || [];

  return (
    <main className="page stack">
      <section className="section-block">
        <div className="section-heading">
          <div>
            <div className="eyebrow">More Jobs</div>
            <h1>Expanded matches across sources and locations.</h1>
          </div>
          <p className="muted max-copy">
            This page keeps the same resume-skill matching but expands the list for deeper exploration.
          </p>
        </div>
        <div className="actions">
          <Link className="btn secondary" href="/jobs">
            Back to top matches
          </Link>
        </div>
      </section>

      {!analysis ? (
        <section className="content-card empty-state">
          <div className="eyebrow">No resume found</div>
          <h2>Upload a resume first to get matched jobs.</h2>
          <Link className="btn" href="/upload">
            Go to Upload
          </Link>
        </section>
      ) : null}

      {loading ? (
        <section className="content-card empty-state">
          <div className="eyebrow">Searching</div>
          <h2>Loading expanded job matches.</h2>
        </section>
      ) : null}

      {error ? <p className="error">{error}</p> : null}

      {jobs.length ? (
        <section className="jobs-board">
          {jobs.map((job: any) => (
            <a key={`${job.title}-${job.company}-${job.url}`} href={job.url || "#"} target={job.url ? "_blank" : undefined} rel={job.url ? "noreferrer" : undefined} className="job-result-card">
              <div className="job-result-main">
                <div>
                  <h2>{job.title}</h2>
                  <p>{job.company || "Unknown company"} - {job.location || "Global"}</p>
                </div>
                <span className="score-pill">{job.match_score || job.score || 0}% match</span>
              </div>
              <div className="job-meta">
                <span>{job.source || "Job source"}</span>
                {job.posted_at ? <span>{job.posted_at}</span> : null}
              </div>
              <div className="job-skill-row">
                {(job.matched_skills || []).slice(0, 8).map((skill: string) => (
                  <span key={skill} className="skill-pill compact">{skill}</span>
                ))}
              </div>
              {(job.missing_skills || []).length ? (
                <p className="muted">Missing: {(job.missing_skills || []).slice(0, 5).join(", ")}</p>
              ) : null}
            </a>
          ))}
        </section>
      ) : null}

      {analysis && !loading && !error && !jobs.length ? (
        <section className="content-card empty-state">
          <div className="eyebrow">No expanded matches</div>
          <h2>No additional jobs were found for the current resume skills.</h2>
          <p className="muted">The top matches page will still show any available high-confidence roles.</p>
        </section>
      ) : null}
    </main>
  );
}
