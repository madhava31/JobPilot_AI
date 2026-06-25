"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { matchJobs } from "../../lib/api";

export default function JobsPage() {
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
    matchJobs(parsed.skills || [], 6, 0)
      .then(setPayload)
      .catch((err) => setError(err?.message || "Could not load matched jobs"))
      .finally(() => setLoading(false));
  }, []);

  const jobs = payload?.jobs || [];

  return (
    <main className="page stack">
      <section className="section-block">
        <div className="section-heading">
          <div>
            <div className="eyebrow">Skill-Matched Jobs</div>
            <h1>Top roles for your resume skills.</h1>
          </div>
          <p className="muted max-copy">
            These roles are ranked by backend match quality using the skills extracted from your latest resume upload.
          </p>
        </div>
        {payload ? (
          <div className="metrics-grid">
            <div className="metric-tile">
              <span>Job Fit Score</span>
              <strong>{payload.job_fit_score || 0}</strong>
            </div>
            <div className="metric-tile">
              <span>Total Matches</span>
              <strong>{payload.total || 0}</strong>
            </div>
            <div className="metric-tile">
              <span>Search Query</span>
              <strong>{payload.query || "Resume skills"}</strong>
            </div>
          </div>
        ) : null}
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
          <h2>Finding roles across multiple sources.</h2>
          <p className="muted">We are ranking jobs by your resume skills.</p>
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
                {(job.matched_skills || []).slice(0, 6).map((skill: string) => (
                  <span key={skill} className="skill-pill compact">{skill}</span>
                ))}
              </div>
              {(job.missing_skills || []).length ? (
                <p className="muted">Missing: {(job.missing_skills || []).slice(0, 4).join(", ")}</p>
              ) : null}
            </a>
          ))}
        </section>
      ) : null}

      {analysis && !loading && !error && !jobs.length ? (
        <section className="content-card empty-state">
          <div className="eyebrow">No matched jobs</div>
          <h2>No strong matches were found for the current resume skills.</h2>
          <p className="muted">Try adding more project skills to the resume or broadening the target role.</p>
        </section>
      ) : null}

      {payload?.has_more ? (
        <div className="actions">
          <Link className="btn" href="/jobs/more">
            More jobs
          </Link>
        </div>
      ) : null}
    </main>
  );
}
