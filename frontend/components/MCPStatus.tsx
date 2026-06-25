"use client";

import { useEffect, useState } from "react";
import { getLocalHealth, getRemoteHealth } from "../lib/api";

type StatusItem = {
  label: string;
  state: string;
  details: string;
};

export default function MCPStatus() {
  const [items, setItems] = useState<StatusItem[]>([
    { label: "Local MCP", state: "Loading", details: "Checking backend tools" },
    { label: "GitHub MCP", state: "Loading", details: "Checking profile analysis" },
    { label: "Brave MCP", state: "Loading", details: "Checking job search" },
  ]);

  useEffect(() => {
    let mounted = true;

    Promise.allSettled([getLocalHealth(), getRemoteHealth()]).then(([local, remote]) => {
      if (!mounted) return;

      const localOk = local.status === "fulfilled";
      const remoteOk = remote.status === "fulfilled";

      setItems([
        {
          label: "Local MCP",
          state: localOk ? "Online" : "Offline",
          details: localOk ? "Resume tools ready" : "Backend unavailable",
        },
        {
          label: "GitHub MCP",
          state: remoteOk ? "Connected" : "Limited",
          details: remoteOk ? "Developer profile analysis ready" : "Using fallback analysis",
        },
        {
          label: "Brave MCP",
          state: remoteOk ? "Connected" : "Limited",
          details: remoteOk ? "Live jobs ready" : "Using fallback search",
        },
      ]);
    });

    return () => {
      mounted = false;
    };
  }, []);

  return (
    <aside className="status-widget">
      <div className="status-title">MCP Status</div>
      <div className="status-list">
        {items.map((item) => (
          <div key={item.label} className="status-row">
            <div>
              <strong>{item.label}</strong>
              <p>{item.details}</p>
            </div>
            <span className={item.state === "Online" || item.state === "Connected" ? "status-pill live" : "status-pill"}>
              {item.state}
            </span>
          </div>
        ))}
      </div>
    </aside>
  );
}
