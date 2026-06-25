"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import MCPStatus from "../components/MCPStatus";

const flow = ["Resume", "LangGraph", "Local MCP", "GitHub MCP", "Brave MCP", "Career Insights"];

const features = [
  {
    title: "Resume Intelligence",
    text: "Extracts skills, summary signals, and job-fit context from a resume PDF.",
  },
  {
    title: "ATS Scoring",
    text: "Scores resume alignment against jobs with deterministic backend logic.",
  },
  {
    title: "GitHub Intelligence",
    text: "Reads developer signals from repositories, languages, and project names.",
  },
  {
    title: "Live Job Discovery",
    text: "Surfaces current roles with clickable links and source attribution.",
  },
  {
    title: "Skill Gap Analysis",
    text: "Highlights what the candidate is missing across matched roles.",
  },
  {
    title: "Learning Roadmaps",
    text: "Turns missing skills into a practical next-step plan.",
  },
];

const architecture = ["Frontend", "FastAPI", "LangGraph", "Local MCP", "GitHub MCP", "Brave MCP"];

export default function HomePage() {
  const [selected, setSelected] = useState("LangGraph");

  const selectedCopy = useMemo(() => {
    switch (selected) {
      case "Frontend":
        return "The app surface where resume upload, results, and architecture walkthroughs live.";
      case "FastAPI":
        return "Receives the PDF, manages caching, and returns the unified analysis response.";
      case "LangGraph":
        return "Orchestrates the workflow and keeps tool calls in the expected order.";
      case "Local MCP":
        return "Hosts resume tools for skills, summary, ATS, skill gaps, and roadmap generation.";
      case "GitHub MCP":
        return "Adds developer profile context from repository activity and language usage.";
      case "Brave MCP":
        return "Finds live jobs and current market signals from the web layer.";
      default:
        return "A clean, interview-friendly workflow from resume to career insights.";
    }
  }, [selected]);

  return (
    <main className="page stack">
      <section className="hero-surface">
        <div className="hero-copy stack">
          <div className="eyebrow">MCP-Powered Career Assistant</div>
          <h1>
            Your Career.
            <span className="gradient-text">Powered by MCP.</span>
          </h1>
          <p className="lead">
            Analyze resumes, evaluate GitHub profiles, discover live jobs, and uncover skill gaps
            through a LangGraph-orchestrated workflow.
          </p>
          <div className="actions">
            <Link className="btn" href="/upload">
              Analyze Resume
            </Link>
            <Link className="btn secondary" href="/architecture">
              View Architecture
            </Link>
          </div>
          <div className="hero-stats">
            <div className="stat-card">
              <span>Workflow</span>
              <strong>Resume to Insights</strong>
            </div>
            <div className="stat-card">
              <span>Stack</span>
              <strong>Next.js + FastAPI + LangGraph</strong>
            </div>
            <div className="stat-card">
              <span>Focus</span>
              <strong>MCP interviews and demos</strong>
            </div>
          </div>
        </div>

        <div className="hero-side stack">
          <div className="glass-panel section-block">
            <div className="section-label">MCP Flow</div>
            <div className="flow-list">
              {flow.map((item, index) => (
                <div key={item} className="flow-step">
                  <span>{String(index + 1).padStart(2, "0")}</span>
                  <strong>{item}</strong>
                </div>
              ))}
            </div>
          </div>
          <MCPStatus />
        </div>
      </section>

      <section className="section-block">
        <div className="section-heading">
          <div>
            <div className="eyebrow">Product Surface</div>
            <h2>Everything the recruiter should see in one glance</h2>
          </div>
          <p className="muted max-copy">
            This frontend is tuned to feel like a startup product, with clear hierarchy and an MCP
            story that is easy to follow.
          </p>
        </div>
        <div className="feature-grid">
          {features.map((feature) => (
            <article key={feature.title} className="feature-card content-card">
              <div className="feature-icon">{feature.title.slice(0, 1)}</div>
              <h3>{feature.title}</h3>
              <p>{feature.text}</p>
            </article>
          ))}
        </div>
      </section>

      <section className="section-block architecture-preview">
        <div className="section-heading">
          <div>
            <div className="eyebrow">Architecture Preview</div>
            <h2>Click the pipeline to inspect each layer</h2>
          </div>
          <p className="muted max-copy">{selectedCopy}</p>
        </div>
        <div className="architecture-row">
          {architecture.map((node) => (
            <button
              key={node}
              className={selected === node ? "arch-node active" : "arch-node"}
              onClick={() => setSelected(node)}
            >
              {node}
            </button>
          ))}
        </div>
      </section>
    </main>
  );
}
