"use client";

import { Check, FileCheck2, RefreshCcw, Send } from "lucide-react";
import { useEffect, useState } from "react";
import { AppShell } from "@/components/app-shell";
import { StatusPill } from "@/components/status-pill";
import { apiFetch, Application } from "@/lib/api";

export default function ApplicationsPage() {
  const [applications, setApplications] = useState<Application[]>([]);
  const [message, setMessage] = useState("");

  async function loadApplications() {
    try {
      setApplications(await apiFetch<Application[]>("/api/applications"));
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unable to load applications");
    }
  }

  useEffect(() => {
    loadApplications();
  }, []);

  async function updateStage(applicationId: number, stage: string) {
    setMessage("");
    try {
      await apiFetch(`/api/applications/${applicationId}/stage`, {
        method: "PATCH",
        body: JSON.stringify({ stage }),
      });
      await loadApplications();
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unable to update application");
    }
  }

  return (
    <AppShell title="Applications" subtitle="Approval queue and submission history">
      <section className="card panel">
        <div className="section-title">
          <h2>Applications</h2>
          <button
            className="button icon secondary"
            title="Refresh applications"
            type="button"
            onClick={loadApplications}
          >
            <RefreshCcw size={17} />
          </button>
        </div>
        {message ? <div className="notice small">{message}</div> : null}
        {applications.length ? (
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Job</th>
                  <th>Stage</th>
                  <th>Updated</th>
                  <th>Notes</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {applications.map((application) => (
                  <tr key={application.id}>
                    <td>#{application.id}</td>
                    <td>#{application.job_id}</td>
                    <td>
                      <StatusPill value={application.stage} />
                    </td>
                    <td>{new Date(application.updated_at).toLocaleString()}</td>
                    <td>{application.notes || "None"}</td>
                    <td>
                      <div className="toolbar">
                        <button
                          className="button icon secondary"
                          title="Mark documents ready"
                          type="button"
                          onClick={() => updateStage(application.id, "documents_ready")}
                        >
                          <FileCheck2 size={17} />
                        </button>
                        <button
                          className="button icon secondary"
                          title="Require approval"
                          type="button"
                          onClick={() => updateStage(application.id, "approval_required")}
                        >
                          <Check size={17} />
                        </button>
                        <button
                          className="button icon secondary"
                          title="Mark submitted"
                          type="button"
                          onClick={() => updateStage(application.id, "submitted")}
                        >
                          <Send size={17} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="empty">No applications tracked</div>
        )}
      </section>
    </AppShell>
  );
}
