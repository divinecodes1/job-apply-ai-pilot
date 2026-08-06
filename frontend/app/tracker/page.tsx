"use client";

import { CircleDot } from "lucide-react";
import { useEffect, useState } from "react";
import { AppShell } from "@/components/app-shell";
import { apiFetch, Application } from "@/lib/api";

const stages = [
  "discovered",
  "verified",
  "analysed",
  "documents_ready",
  "approval_required",
  "form_prepared",
  "submitted",
  "assessment",
  "interview",
  "offer",
];

export default function TrackerPage() {
  const [applications, setApplications] = useState<Application[]>([]);
  const [message, setMessage] = useState("");

  useEffect(() => {
    apiFetch<Application[]>("/api/applications")
      .then(setApplications)
      .catch((error) => setMessage(error instanceof Error ? error.message : "Unable to load tracker"));
  }, []);

  return (
    <AppShell title="Tracker" subtitle="Pipeline stage distribution">
      <section className="card panel">
        <div className="section-title">
          <h2>Pipeline</h2>
        </div>
        {message ? <div className="notice small">{message}</div> : null}
        <div className="grid">
          {stages.map((stage) => {
            const count = applications.filter((item) => item.stage === stage).length;

            return (
              <div className="notice" key={stage}>
                <div className="section-title" style={{ marginBottom: 0 }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                    <CircleDot size={17} color="var(--accent)" />
                    <strong>{stage.replaceAll("_", " ")}</strong>
                  </div>
                  <strong>{count}</strong>
                </div>
              </div>
            );
          })}
        </div>
      </section>
    </AppShell>
  );
}
