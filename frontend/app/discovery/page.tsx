"use client";

import { Compass, RefreshCcw } from "lucide-react";
import { FormEvent, useState } from "react";
import { AppShell } from "@/components/app-shell";
import { StatusPill } from "@/components/status-pill";
import { apiFetch, DiscoveryRunResponse } from "@/lib/api";

export default function DiscoveryPage() {
  const [query, setQuery] = useState("software");
  const [location, setLocation] = useState("Berlin");
  const [result, setResult] = useState<DiscoveryRunResponse | null>(null);
  const [message, setMessage] = useState("");

  async function runDiscovery(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setMessage("");
    try {
      setResult(
        await apiFetch<DiscoveryRunResponse>("/api/discovery/run", {
          method: "POST",
          body: JSON.stringify({ query, location, limit: 3 }),
        }),
      );
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unable to run discovery");
    }
  }

  return (
    <AppShell title="Discovery" subtitle="Local discovery run for phase 3">
      <div className="grid two-col">
        <section className="card panel">
          <div className="section-title">
            <h2>Run Discovery</h2>
          </div>
          <form className="form" onSubmit={runDiscovery}>
            <div className="field">
              <label htmlFor="query">Search focus</label>
              <input className="input" id="query" value={query} onChange={(event) => setQuery(event.target.value)} />
            </div>
            <div className="field">
              <label htmlFor="location">Location</label>
              <input
                className="input"
                id="location"
                value={location}
                onChange={(event) => setLocation(event.target.value)}
              />
            </div>
            <button className="button" type="submit">
              <Compass size={17} />
              Run local discovery
            </button>
          </form>
          {message ? <div className="notice small" style={{ marginTop: 14 }}>{message}</div> : null}
        </section>

        <section className="card panel">
          <div className="section-title">
            <h2>Results</h2>
            <RefreshCcw size={17} color="var(--muted)" />
          </div>
          {result ? (
            <div className="grid">
              <div className="notice small">
                Created {result.created} jobs, found {result.duplicates} duplicates from {result.source}.
              </div>
              <div className="table-wrap">
                <table className="table">
                  <thead>
                    <tr>
                      <th>Role</th>
                      <th>Company</th>
                      <th>Decision</th>
                      <th>Score</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.jobs.map((item) => (
                      <tr key={`${item.job.id}-${item.is_duplicate}`}>
                        <td>{item.job.title}</td>
                        <td>{item.job.company}</td>
                        <td>
                          <StatusPill value={item.match_report?.eligibility_decision ?? "manual_review"} />
                        </td>
                        <td>{item.match_report ? `${item.match_report.total_score.toFixed(0)}%` : "N/A"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          ) : (
            <div className="empty">No discovery run yet</div>
          )}
        </section>
      </div>
    </AppShell>
  );
}
