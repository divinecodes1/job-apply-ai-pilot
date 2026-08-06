"use client";

import { Bot, HelpCircle, ShieldCheck } from "lucide-react";
import { FormEvent, useEffect, useState } from "react";
import { AppShell } from "@/components/app-shell";
import { apiFetch, Application, AutomationPackage, ScreeningAnswerResponse } from "@/lib/api";

export default function AutomationPage() {
  const [applications, setApplications] = useState<Application[]>([]);
  const [selectedApplication, setSelectedApplication] = useState("");
  const [automationPackage, setAutomationPackage] = useState<AutomationPackage | null>(null);
  const [screening, setScreening] = useState<ScreeningAnswerResponse | null>(null);
  const [questions, setQuestions] = useState("What is your weekly availability?\nWhat relevant skills do you have?");
  const [message, setMessage] = useState("");

  useEffect(() => {
    apiFetch<Application[]>("/api/applications")
      .then(setApplications)
      .catch((error) => setMessage(error instanceof Error ? error.message : "Unable to load applications"));
  }, []);

  async function prepare(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setMessage("");
    try {
      setAutomationPackage(
        await apiFetch<AutomationPackage>("/api/automation/prepare", {
          method: "POST",
          body: JSON.stringify({ application_id: Number(selectedApplication) }),
        }),
      );
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unable to prepare automation package");
    }
  }

  async function generateAnswers() {
    setMessage("");
    try {
      setScreening(
        await apiFetch<ScreeningAnswerResponse>("/api/screening-answers/generate", {
          method: "POST",
          body: JSON.stringify({
            application_id: Number(selectedApplication),
            questions: questions.split("\n").map((item) => item.trim()).filter(Boolean),
          }),
        }),
      );
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unable to generate screening answers");
    }
  }

  return (
    <AppShell title="Automation" subtitle="Assisted form completion with mandatory stop rules">
      <div className="grid two-col">
        <section className="card panel">
          <div className="section-title">
            <h2>Prepare Form Package</h2>
          </div>
          <form className="form" onSubmit={prepare}>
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
            <button className="button" type="submit">
              <Bot size={17} />
              Prepare
            </button>
          </form>
          {message ? <div className="notice small" style={{ marginTop: 14 }}>{message}</div> : null}

          <div className="section-title" style={{ marginTop: 20 }}>
            <h2>Screening Answers</h2>
          </div>
          <div className="form">
            <div className="field">
              <label htmlFor="questions">Questions</label>
              <textarea
                className="textarea"
                id="questions"
                value={questions}
                onChange={(event) => setQuestions(event.target.value)}
              />
            </div>
            <button className="button secondary" type="button" onClick={generateAnswers} disabled={!selectedApplication}>
              <HelpCircle size={17} />
              Draft answers
            </button>
          </div>
        </section>

        <section className="card panel">
          <div className="section-title">
            <h2>Prepared Package</h2>
            <ShieldCheck size={17} color="var(--accent)" />
          </div>
          {automationPackage ? (
            <div className="grid">
              <div className="notice small">
                Level: {automationPackage.automation_level.replaceAll("_", " ")}. Submission allowed:{" "}
                {automationPackage.submission_allowed ? "yes" : "no"}.
              </div>
              <ul className="stack-list">
                {automationPackage.field_mappings.map((mapping) => (
                  <li className="notice small" key={mapping.field_label}>
                    <strong>{mapping.field_label}:</strong> {mapping.value || "Needs review"}{" "}
                    {mapping.requires_review ? "(review)" : ""}
                  </li>
                ))}
              </ul>
              <div>
                <h2 className="small">Stop Conditions</h2>
                <ul className="stack-list">
                  {automationPackage.stop_conditions.map((condition) => (
                    <li className="notice small" key={condition}>{condition}</li>
                  ))}
                </ul>
              </div>
            </div>
          ) : (
            <div className="empty">No automation package prepared</div>
          )}
          {screening ? (
            <div className="grid" style={{ marginTop: 16 }}>
              <div className="section-title">
                <h2>Draft Answers</h2>
              </div>
              {screening.answers.map((answer) => (
                <div className="notice small" key={answer.question}>
                  <strong>{answer.question}</strong>
                  <div>{answer.answer}</div>
                </div>
              ))}
            </div>
          ) : null}
        </section>
      </div>
    </AppShell>
  );
}
