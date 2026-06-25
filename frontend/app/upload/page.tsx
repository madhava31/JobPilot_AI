"use client";

import { DragEvent, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { uploadResume } from "../../lib/api";

const pipeline = [
  "Resume parsed",
  "Skills extracted",
  "ATS calculated",
  "GitHub analyzed",
  "Jobs retrieved",
  "Skill gaps generated",
  "Roadmap generated",
];

export default function UploadPage() {
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [stepsDone, setStepsDone] = useState(0);
  const [isDragging, setIsDragging] = useState(false);
  const router = useRouter();

  const preview = useMemo(() => {
    if (!file) return null;
    return {
      name: file.name,
      size: `${Math.max(1, Math.round(file.size / 1024))} KB`,
      time: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
    };
  }, [file]);

  const handleFile = (picked: File | null) => {
    setFile(picked);
    setError("");
  };

  const submit = async () => {
    if (!file) return;
    setLoading(true);
    setError("");
    setStepsDone(0);

    const timer = window.setInterval(() => {
      setStepsDone((current) => Math.min(current + 1, pipeline.length));
    }, 650);

    try {
      const result = await uploadResume(file);
      window.clearInterval(timer);
      setStepsDone(pipeline.length);
      sessionStorage.setItem("jobpilot_results", JSON.stringify(result));
      router.push("/results");
    } catch (err: any) {
      window.clearInterval(timer);
      setError(err?.message || "Analysis failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="page stack">
      <section className="section-block upload-hero">
        <div className="section-heading">
          <div>
            <div className="eyebrow">Upload</div>
            <h1>Drop your resume PDF and let the pipeline work.</h1>
          </div>
          <p className="muted max-copy">
            The backend will extract skills, score ATS fit, inspect GitHub signals, and discover
            live jobs in one pass.
          </p>
        </div>

        <div
          className={isDragging ? "upload-zone dragging" : "upload-zone"}
          onDragOver={(event) => {
            event.preventDefault();
            setIsDragging(true);
          }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={(event: DragEvent<HTMLDivElement>) => {
            event.preventDefault();
            setIsDragging(false);
            handleFile(event.dataTransfer.files?.[0] || null);
          }}
        >
          <input type="file" accept=".pdf" onChange={(e) => handleFile(e.target.files?.[0] || null)} />
          <div className="upload-copy">
            <div className="upload-badge">PDF only</div>
            <h2>{file ? file.name : "Drag and drop your resume here"}</h2>
            <p>{file ? "Ready to analyze" : "Or click to choose a file from your device."}</p>
          </div>
        </div>

        {preview ? (
          <div className="preview-grid">
            <div className="preview-card">
              <span>File Name</span>
              <strong>{preview.name}</strong>
            </div>
            <div className="preview-card">
              <span>File Size</span>
              <strong>{preview.size}</strong>
            </div>
            <div className="preview-card">
              <span>Upload Time</span>
              <strong>{preview.time}</strong>
            </div>
          </div>
        ) : null}

        <div className="actions">
          <button className="btn" onClick={submit} disabled={!file || loading}>
            {loading ? "Analyzing..." : "Analyze Resume"}
          </button>
          <button className="btn secondary" onClick={() => handleFile(null)} disabled={!file || loading}>
            Clear
          </button>
        </div>
        {error ? <p className="error">{error}</p> : null}
      </section>

      {loading ? (
        <section className="section-block">
          <div className="section-heading">
            <div>
              <div className="eyebrow">Processing</div>
              <h2>Pipeline status</h2>
            </div>
            <p className="muted">The system is moving through the MCP workflow in order.</p>
          </div>
          <div className="pipeline">
            {pipeline.map((step, index) => (
              <div key={step} className={index < stepsDone ? "pipeline-step done" : "pipeline-step"}>
                <span>{index < stepsDone ? "✓" : index + 1}</span>
                <p>{step}</p>
              </div>
            ))}
          </div>
        </section>
      ) : null}
    </main>
  );
}
