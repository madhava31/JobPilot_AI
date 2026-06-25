"use client";

import { useMemo, useState } from "react";

const nodes = [
  {
    name: "Frontend",
    purpose: "Collects the resume upload and renders the analysis experience.",
    responsibilities: "Navigation, upload flow, result rendering, and MCP visibility.",
    dataFlow: "File upload -> API request -> results display.",
    apis: "POST /analyze, GET /mcp/*",
  },
  {
    name: "FastAPI",
    purpose: "Handles the request lifecycle and returns the unified analysis payload.",
    responsibilities: "Cache, parse, validate, and orchestrate the backend workflow.",
    dataFlow: "Receives PDF -> extracts text -> sends to LangGraph.",
    apis: "POST /analyze",
  },
  {
    name: "LangGraph",
    purpose: "Orchestrates the tool chain in the required order.",
    responsibilities: "State management, node sequencing, and output assembly.",
    dataFlow: "Resume -> Local MCP -> GitHub MCP -> Brave MCP -> final response.",
    apis: "Graph invocation",
  },
  {
    name: "Local MCP",
    purpose: "Hosts the resume intelligence tools.",
    responsibilities: "Skills, summary, ATS, skill gap, and roadmap generation.",
    dataFlow: "Consumes resume text and live jobs.",
    apis: "extract_skills, generate_summary, calculate_ats, skill_gap_analysis, generate_roadmap",
  },
  {
    name: "GitHub MCP",
    purpose: "Adds developer profile context.",
    responsibilities: "Repository and language signal extraction.",
    dataFlow: "Resume text + skills -> GitHub insights.",
    apis: "GitHub analysis client",
  },
  {
    name: "Brave MCP",
    purpose: "Finds current job opportunities.",
    responsibilities: "Job search and live market data.",
    dataFlow: "Skills -> query -> live jobs.",
    apis: "Brave search client",
  },
];

export default function ArchitecturePage() {
  const [active, setActive] = useState(nodes[2].name);
  const current = useMemo(() => nodes.find((node) => node.name === active) || nodes[0], [active]);

  return (
    <main className="page stack">
      <section className="section-block">
        <div className="section-heading">
          <div>
            <div className="eyebrow">Architecture</div>
            <h1>Interactive MCP workflow map</h1>
          </div>
          <p className="muted max-copy">
            This page makes the system design obvious: resume in, LangGraph in the middle, MCP tools
            on the sides, and career insights out.
          </p>
        </div>
      </section>

      <section className="architecture-layout">
        <div className="architecture-stack">
          {nodes.map((node) => (
            <button
              key={node.name}
              className={active === node.name ? "architecture-node active" : "architecture-node"}
              onClick={() => setActive(node.name)}
            >
              <strong>{node.name}</strong>
              <span>{node.purpose}</span>
            </button>
          ))}
        </div>

        <aside className="content-card architecture-panel">
          <div className="card-heading">
            <h2>{current.name}</h2>
            <span className="badge">Selected node</span>
          </div>
          <div className="stack tight">
            <div className="group-row">
              <strong>Purpose</strong>
              <p>{current.purpose}</p>
            </div>
            <div className="group-row">
              <strong>Responsibilities</strong>
              <p>{current.responsibilities}</p>
            </div>
            <div className="group-row">
              <strong>Data Flow</strong>
              <p>{current.dataFlow}</p>
            </div>
            <div className="group-row">
              <strong>APIs Used</strong>
              <p>{current.apis}</p>
            </div>
          </div>
        </aside>
      </section>
    </main>
  );
}
