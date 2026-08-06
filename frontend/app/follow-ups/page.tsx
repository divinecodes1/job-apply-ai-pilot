"use client";

import { MailCheck, PenLine } from "lucide-react";
import { FormEvent, useEffect, useState } from "react";
import { AppShell } from "@/components/app-shell";
import { StatusPill } from "@/components/status-pill";
import { apiFetch, Application, EmailScanResponse, FollowUpDraftResponse } from "@/lib/api";

export default function FollowUpsPage() {
  const [applications, setApplications] = useState<Application[]>([]);
  const [selectedApplication, setSelectedApplication] = useState("");
  const [emailText, setEmailText] = useState("");
  const [scan, setScan] = useState<EmailScanResponse | null>(null);
  const [draft, setDraft] = useState<FollowUpDraftResponse | null>(null);
  const [message, setMessage] = useState("");

  useEffect(() => {
    apiFetch<Application[]>("/api/applications")
      .then(setApplications)
      .catch((error) => setMessage(error instanceof Error ? error.message : "Unable to load applications"));
  }, []);

  async function scanEmail(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setMessage("");
    try {
      setScan(
        await apiFetch<EmailScanResponse>("/api/follow-ups/scan-email", {
          method: "POST",
          body: JSON.stringify({ application_id: Number(selectedApplication), email_text: emailText }),
        }),
      );
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unable to scan email");
    }
  }

  async function draftFollowUp() {
    setMessage("");
    try {
      setDraft(
        await apiFetch<FollowUpDraftResponse>("/api/follow-ups/draft", {
          method: "POST",
          body: JSON.stringify({ application_id: Number(selectedApplication) }),
        }),
      );
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unable to draft follow-up");
    }
  }

  return (
    <AppShell title="Follow-Ups" subtitle="Email status detection and recruiter follow-up drafts">
      <div className="grid two-col">
        <section className="card panel">
          <div className="section-title">
            <h2>Email Scan</h2>
          </div>
          <form className="form" onSubmit={scanEmail}>
            <div className="field">
              <label htmlFor="application">Application</label>
              <select
                className="input"
                id="application"
                value={selectedApplication}
                onChange={(event) => setSelectedApplication(event.target.value)}
                required
              >
                <option value="">Select application</option>
                {applications.map((application) => (
                  <option key={application.id} value={application.id}>
                    #{application.id} - job #{application.job_id}
                  </option>
                ))}
              </select>
            </div>
            <div className="field">
              <label htmlFor="emailText">Recruiter email text</label>
              <textarea
                className="textarea"
                id="emailText"
                value={emailText}
                onChange={(event) => setEmailText(event.target.value)}
                required
              />
            </div>
            <div className="toolbar">
              <button className="button" type="submit">
                <MailCheck size={17} />
                Scan
              </button>
              <button className="button secondary" type="button" onClick={draftFollowUp} disabled={!selectedApplication}>
                <PenLine size={17} />
                Draft follow-up
              </button>
            </div>
          </form>
          {message ? <div className="notice small" style={{ marginTop: 14 }}>{message}</div> : null}
        </section>

        <section className="card panel">
          <div className="section-title">
            <h2>Status & Draft</h2>
          </div>
          {scan ? (
            <div className="notice small">
              Detected <StatusPill value={scan.detected_stage} /> with {(scan.confidence * 100).toFixed(0)}%
              confidence: {scan.reasons.join(", ")}
            </div>
          ) : null}
          {draft ? (
            <div className="grid" style={{ marginTop: 16 }}>
              <div className="notice small">
                <strong>{draft.subject}</strong>
              </div>
              <pre className="preview">{draft.body}</pre>
            </div>
          ) : null}
          {!scan && !draft ? <div className="empty">No email scan or draft yet</div> : null}
        </section>
      </div>
    </AppShell>
  );
}
