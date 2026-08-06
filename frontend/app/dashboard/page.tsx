"use client";

import { AlertTriangle, BriefcaseBusiness, CheckCircle2, ClipboardList, Save } from "lucide-react";
import { FormEvent, useEffect, useState } from "react";
import { AppShell } from "@/components/app-shell";
import { MetricCard } from "@/components/metric-card";
import { StatusPill } from "@/components/status-pill";
import { apiFetch, Application, Candidate, Job } from "@/lib/api";

export default function DashboardPage() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [applications, setApplications] = useState<Application[]>([]);
  const [candidate, setCandidate] = useState<Candidate | null>(null);
  const [message, setMessage] = useState("");
  const [profileForm, setProfileForm] = useState({
    full_name: "",
    headline: "",
    skills: "",
    preferred_locations: "",
    weekly_availability_hours: "20",
  });

  useEffect(() => {
    apiFetch<Candidate>("/api/candidates/me")
      .then((candidateData) => {
        setCandidate(candidateData);
        return Promise.all([
          apiFetch<Job[]>("/api/jobs"),
          apiFetch<Application[]>("/api/applications"),
        ]);
      })
      .then(([jobData, applicationData]) => {
        setJobs(jobData);
        setApplications(applicationData);
      })
      .catch((error) => setMessage(error instanceof Error ? error.message : "Unable to load dashboard"));
  }, []);

  async function createProfile(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setMessage("");

    try {
      const created = await apiFetch<Candidate>("/api/candidates/me", {
        method: "POST",
        body: JSON.stringify({
          full_name: profileForm.full_name,
          headline: profileForm.headline || null,
          skills: profileForm.skills
            .split(",")
            .map((skill) => skill.trim())
            .filter(Boolean),
          preferred_locations: profileForm.preferred_locations
            .split(",")
            .map((location) => location.trim())
            .filter(Boolean),
          weekly_availability_hours: Number(profileForm.weekly_availability_hours) || null,
          education: [],
          experience: [],
          projects: [],
          certifications: [],
          languages: [],
          work_authorization: {},
          relocation_willingness: false,
          target_job_categories: [],
        }),
      });

      setCandidate(created);
      setMessage("");
      setJobs(await apiFetch<Job[]>("/api/jobs"));
      setApplications(await apiFetch<Application[]>("/api/applications"));
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unable to save profile");
    }
  }

  return (
    <AppShell
      title="Dashboard"
      subtitle={candidate?.full_name ? `${candidate.full_name} - ${candidate.headline ?? "Candidate"}` : "Application control room"}
    >
      <div className="grid metrics">
        <MetricCard icon={BriefcaseBusiness} label="Jobs imported" value={jobs.length} />
        <MetricCard icon={ClipboardList} label="Tracked applications" value={applications.length} />
        <MetricCard
          icon={CheckCircle2}
          label="Submitted"
          value={applications.filter((item) => item.stage === "submitted").length}
        />
        <MetricCard
          icon={AlertTriangle}
          label="Needs approval"
          value={applications.filter((item) => item.stage === "approval_required").length}
        />
      </div>

      <div className="grid two-col" style={{ marginTop: 16 }}>
        <section className="card panel">
          <div className="section-title">
            <h2>Recent Jobs</h2>
          </div>
          {message ? <div className="notice small">{message}</div> : null}
          {jobs.length ? (
            <div className="table-wrap">
              <table className="table">
                <thead>
                  <tr>
                    <th>Role</th>
                    <th>Company</th>
                    <th>Type</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {jobs.slice(0, 6).map((job) => (
                    <tr key={job.id}>
                      <td>{job.title}</td>
                      <td>{job.company}</td>
                      <td>{job.employment_type.replaceAll("_", " ")}</td>
                      <td>
                        <StatusPill value={job.status} />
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
            <h2>Candidate Profile</h2>
          </div>
          {candidate ? (
            <div className="grid">
              <div>
                <strong>{candidate.full_name}</strong>
                <div className="muted small">{candidate.headline ?? "No headline"}</div>
              </div>
              <div>
                <div className="muted small">Availability</div>
                <strong>{candidate.weekly_availability_hours ?? 0} hours/week</strong>
              </div>
              <div>
                <div className="muted small">Skills</div>
                <strong>{candidate.skills.slice(0, 6).join(", ") || "No skills saved"}</strong>
              </div>
            </div>
          ) : (
            <form className="form" onSubmit={createProfile}>
              <div className="field">
                <label htmlFor="full_name">Full name</label>
                <input
                  className="input"
                  id="full_name"
                  value={profileForm.full_name}
                  onChange={(event) => setProfileForm({ ...profileForm, full_name: event.target.value })}
                  required
                />
              </div>
              <div className="field">
                <label htmlFor="headline">Headline</label>
                <input
                  className="input"
                  id="headline"
                  value={profileForm.headline}
                  onChange={(event) => setProfileForm({ ...profileForm, headline: event.target.value })}
                />
              </div>
              <div className="field">
                <label htmlFor="skills">Skills</label>
                <input
                  className="input"
                  id="skills"
                  value={profileForm.skills}
                  onChange={(event) => setProfileForm({ ...profileForm, skills: event.target.value })}
                />
              </div>
              <div className="field">
                <label htmlFor="preferred_locations">Locations</label>
                <input
                  className="input"
                  id="preferred_locations"
                  value={profileForm.preferred_locations}
                  onChange={(event) =>
                    setProfileForm({ ...profileForm, preferred_locations: event.target.value })
                  }
                />
              </div>
              <div className="field">
                <label htmlFor="weekly_availability_hours">Weekly hours</label>
                <input
                  className="input"
                  id="weekly_availability_hours"
                  min="1"
                  type="number"
                  value={profileForm.weekly_availability_hours}
                  onChange={(event) =>
                    setProfileForm({ ...profileForm, weekly_availability_hours: event.target.value })
                  }
                />
              </div>
              <button className="button" type="submit">
                <Save size={17} />
                Save profile
              </button>
            </form>
          )}
        </section>
      </div>
    </AppShell>
  );
}
