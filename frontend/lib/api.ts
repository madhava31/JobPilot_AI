export type AnalyzeResponse = Record<string, any>;

const BASE_URL = process.env.NEXT_PUBLIC_BACKEND_URL || "http://127.0.0.1:8000";

async function request(path: string, init?: RequestInit) {
  const response = await fetch(`${BASE_URL}${path}`, init);
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json();
}

export async function uploadResume(file: File): Promise<AnalyzeResponse> {
  const formData = new FormData();
  formData.append("file", file);
  return request("/analyze", { method: "POST", body: formData });
}

export async function analyzeResume(file: File): Promise<AnalyzeResponse> {
  return uploadResume(file);
}

export async function matchJobs(skills: string[], limit = 6, offset = 0): Promise<Record<string, any>> {
  return request("/jobs/match", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ skills, limit, offset }),
  });
}

export async function getMcpTools(): Promise<string[]> {
  const payload = await request("/mcp/tools");
  return Array.isArray(payload?.tools) ? payload.tools : [];
}

export async function getLocalHealth(): Promise<Record<string, any>> {
  return request("/mcp/local/health");
}

export async function getRemoteHealth(): Promise<Record<string, any>> {
  return request("/mcp/remote/health");
}
