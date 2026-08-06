"use client";

import { ClipboardPlus, Plus, RefreshCcw } from "lucide-react";
import { FormEvent, useEffect, useState } from "react";
import { AppShell } from "@/components/app-shell";
import { StatusPill } from "@/components/status-pill";
import { apiFetch, Job } from "@/lib/api";

export default function JobsPage() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [message, setMessage] = useState("");
  const [form, setForm] = useState({
    title: "",
    company: "",
    source: "manual",
    location: "",
    description: "",
  });

  async function loadJobs() {
    try {
      setJobs(await apiFetch<Job[]>("/api/jobs"));
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unable to load jobs");
    }
  }

  useEffect(() => {
    loadJobs();
  }, []);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setMessage("");

    try {
      await apiFetch("/api/jobs", {
        method: "POST",
        body: JSON.stringify({
          ...form,
          source_tier: "manual",
          discovered_url: null,
          original_url: null,
        }),
      });
      setForm({ title: "", company: "", source: "manual", location: "", description: "" });
      await loadJobs();
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unable to import job");
    }
  }

  async function trackJob(jobId: number) {
    setMessage("");
    try {
      await apiFetch("/api/applications", {
        method: "POST",
        body: JSON.stringify({ job_id: jobId }),
      });
      setMessage("Application added to tracker");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unable to track job");
    }
  }

  return (
    <AppShell title="Jobs" subtitle="Manual import and reviewed opportunity feed">
      <div className="grid two-col">
        <section className="card panel">
          <div className="section-title">
            <h2>Job Feed</h2>
            <button className="button icon secondary" title="Refresh jobs" type="button" onClick={loadJobs}>
              <RefreshCcw size={17} />
            </button>
          </div>
          {message ? <div className="notice small">{message}</div> : null}
          {jobs.length ? (
            <div className="table-wrap">
              <table className="table">
                <thead>
                  <tr>
                    <th>Role</th>
                    <th>Company</th>
                    <th>Location</th>
                    <th>Status</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  {jobs.map((job) => (
                    <tr key={job.id}>
                      <td>{job.title}</td>
                      <td>{job.company}</td>
                      <td>{job.location ?? "Remote"}</td>
                      <td>
                        <StatusPill value={job.status} />
                      </td>
                      <td>
                        <button className="button secondary" type="button" onClick={() => trackJob(job.id)}>
                          <ClipboardPlus size={17} />
                          Track
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="empty">No jobs imported</div>
          )}
        </section>

        <section className="card panel">
          <div className="section-title">
            <h2>Import Job</h2>
          </div>
          <form className="form" onSubmit={submit}>
            <div className="field">
              <label htmlFor="title">Role</label>
              <input
                className="input"
                id="title"
                value={form.title}
                onChange={(event) => setForm({ ...form, title: event.target.value })}
                required
              />
            </div>
            <div className="field">
              <label htmlFor="company">Company</label>
              <input
                className="input"
                id="company"
                value={form.company}
                onChange={(event) => setForm({ ...form, company: event.target.value })}
                required
              />
            </div>
            <div className="field">
              <label htmlFor="location">Location</label>
              <input
                className="input"
                id="location"
                value={form.location}
                onChange={(event) => setForm({ ...form, location: event.target.value })}
              />
            </div>
            <div className="field">
              <label htmlFor="description">Description</label>
              <textarea
                className="textarea"
                id="description"
                value={form.description}
                onChange={(event) => setForm({ ...form, description: event.target.value })}
                required
              />
            </div>
            <button className="button" type="submit">
              <Plus size={17} />
              Import
            </button>
          </form>
        </section>
      </div>
    </AppShell>
  );
}
