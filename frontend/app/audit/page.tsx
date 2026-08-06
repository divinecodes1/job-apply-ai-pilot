"use client";

import { RefreshCcw } from "lucide-react";
import { useEffect, useState } from "react";
import { AppShell } from "@/components/app-shell";
import { apiFetch, AuditEvent } from "@/lib/api";

export default function AuditPage() {
  const [events, setEvents] = useState<AuditEvent[]>([]);
  const [message, setMessage] = useState("");

  async function loadEvents() {
    try {
      setEvents(await apiFetch<AuditEvent[]>("/api/audit-events"));
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unable to load audit log");
    }
  }

  useEffect(() => {
    loadEvents();
  }, []);

  return (
    <AppShell title="Audit" subtitle="Decision trace for generated and tracked work">
      <section className="card panel">
        <div className="section-title">
          <h2>Recent Events</h2>
          <button className="button icon secondary" title="Refresh audit events" type="button" onClick={loadEvents}>
            <RefreshCcw size={17} />
          </button>
        </div>
        {message ? <div className="notice small">{message}</div> : null}
        {events.length ? (
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Time</th>
                  <th>Agent</th>
                  <th>Action</th>
                  <th>Decision</th>
                </tr>
              </thead>
              <tbody>
                {events.map((event) => (
                  <tr key={event.id}>
                    <td>{new Date(event.created_at).toLocaleString()}</td>
                    <td>{event.agent_name}</td>
                    <td>{event.action.replaceAll("_", " ")}</td>
                    <td>{event.decision}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="empty">No audit events</div>
        )}
      </section>
    </AppShell>
  );
}
