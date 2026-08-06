"use client";

import { CheckCircle2, Eye, FileText, RefreshCcw } from "lucide-react";
import { FormEvent, useEffect, useState } from "react";
import { AppShell } from "@/components/app-shell";
import { StatusPill } from "@/components/status-pill";
import { apiFetch, Application, DocumentContent, DocumentVersion, Job } from "@/lib/api";

export default function DocumentsPage() {
  const [documents, setDocuments] = useState<DocumentVersion[]>([]);
  const [applications, setApplications] = useState<Application[]>([]);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [message, setMessage] = useState("");
  const [preview, setPreview] = useState<DocumentContent | null>(null);
  const [form, setForm] = useState({
    job_id: "",
    application_id: "",
    doc_type: "resume",
    master_variant: "full_stack_ai_engineering",
  });

  async function loadData() {
    try {
      const [documentData, applicationData, jobData] = await Promise.all([
        apiFetch<DocumentVersion[]>("/api/documents"),
        apiFetch<Application[]>("/api/applications"),
        apiFetch<Job[]>("/api/jobs"),
      ]);
      setDocuments(documentData);
      setApplications(applicationData);
      setJobs(jobData);
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unable to load documents");
    }
  }

  useEffect(() => {
    loadData();
  }, []);

  async function generate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setMessage("");
    try {
      await apiFetch<DocumentVersion>("/api/documents/generate", {
        method: "POST",
        body: JSON.stringify({
          job_id: Number(form.job_id),
          application_id: form.application_id ? Number(form.application_id) : null,
          doc_type: form.doc_type,
          master_variant: form.doc_type === "resume" ? form.master_variant : null,
        }),
      });
      await loadData();
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unable to generate document");
    }
  }

  async function approve(documentId: number) {
    setMessage("");
    try {
      await apiFetch(`/api/documents/${documentId}/approval`, {
        method: "PATCH",
        body: JSON.stringify({ approval_status: "approved" }),
      });
      await loadData();
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unable to approve document");
    }
  }

  async function openPreview(documentId: number) {
    setMessage("");
    try {
      setPreview(await apiFetch<DocumentContent>(`/api/documents/${documentId}/content`));
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unable to open document");
    }
  }

  return (
    <AppShell title="Documents" subtitle="Resume and cover-letter drafts for review">
      <div className="grid two-col">
        <section className="card panel">
          <div className="section-title">
            <h2>Generated Drafts</h2>
            <button className="button icon secondary" title="Refresh documents" type="button" onClick={loadData}>
              <RefreshCcw size={17} />
            </button>
          </div>
          {message ? <div className="notice small">{message}</div> : null}
          {documents.length ? (
            <div className="table-wrap">
              <table className="table">
                <thead>
                  <tr>
                    <th>Type</th>
                    <th>Job</th>
                    <th>Status</th>
                    <th>File</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  {documents.map((document) => (
                    <tr key={document.id}>
                      <td>{document.doc_type.replaceAll("_", " ")}</td>
                      <td>{document.job_id ? `#${document.job_id}` : "General"}</td>
                      <td>
                        <StatusPill value={document.approval_status} />
                      </td>
                      <td className="small">{document.file_path}</td>
                      <td>
                        <div className="toolbar">
                          <button
                            className="button icon secondary"
                            title="Preview document"
                            type="button"
                            onClick={() => openPreview(document.id)}
                          >
                            <Eye size={17} />
                          </button>
                          <button
                            className="button icon secondary"
                            title="Approve document"
                            type="button"
                            onClick={() => approve(document.id)}
                          >
                            <CheckCircle2 size={17} />
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="empty">No document drafts</div>
          )}
        </section>

        <section className="card panel">
          <div className="section-title">
            <h2>Generate Draft</h2>
          </div>
          <form className="form" onSubmit={generate}>
            <div className="field">
              <label htmlFor="job_id">Job</label>
              <select
                className="input"
                id="job_id"
                value={form.job_id}
                onChange={(event) => setForm({ ...form, job_id: event.target.value })}
                required
              >
                <option value="">Select job</option>
                {jobs.map((job) => (
                  <option key={job.id} value={job.id}>
                    #{job.id} - {job.title}
                  </option>
                ))}
              </select>
            </div>
            <div className="field">
              <label htmlFor="application_id">Application</label>
              <select
                className="input"
                id="application_id"
                value={form.application_id}
                onChange={(event) => setForm({ ...form, application_id: event.target.value })}
              >
                <option value="">No application</option>
                {applications.map((application) => (
                  <option key={application.id} value={application.id}>
                    #{application.id} - job #{application.job_id}
                  </option>
                ))}
              </select>
            </div>
            <div className="field">
              <label htmlFor="doc_type">Document type</label>
              <select
                className="input"
                id="doc_type"
                value={form.doc_type}
                onChange={(event) => setForm({ ...form, doc_type: event.target.value })}
              >
                <option value="resume">Resume</option>
                <option value="cover_letter">Cover letter</option>
              </select>
            </div>
            <button className="button" type="submit">
              <FileText size={17} />
              Generate
            </button>
          </form>
          {preview ? (
            <div style={{ marginTop: 18 }}>
              <div className="section-title">
                <h2>Preview</h2>
              </div>
              <pre className="preview">{preview.content}</pre>
            </div>
          ) : null}
        </section>
      </div>
    </AppShell>
  );
}
