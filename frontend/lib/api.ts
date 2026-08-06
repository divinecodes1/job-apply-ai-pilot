export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000";

export type Job = {
  id: number;
  company: string;
  title: string;
  location?: string | null;
  employment_type: string;
  status: string;
  source: string;
  created_at: string;
};

export type MatchReport = {
  id: number;
  job_id: number;
  candidate_id: number;
  total_score: number;
  strong_matches: string[];
  transferable_skills: string[];
  missing_skills: string[];
  eligibility_decision: string;
  eligibility_reasons: string[];
  explanation: string;
  created_at: string;
};

export type Application = {
  id: number;
  job_id: number;
  candidate_id: number;
  stage: string;
  notes: string;
  updated_at: string;
};

export type Candidate = {
  id: number;
  full_name: string;
  headline?: string | null;
  skills: string[];
  preferred_locations: string[];
  weekly_availability_hours?: number | null;
};

export type DocumentVersion = {
  id: number;
  candidate_id: number;
  job_id: number | null;
  application_id: number | null;
  doc_type: string;
  master_variant: string | null;
  file_path: string;
  generated_at: string;
  approval_status: string;
};

export type DocumentContent = {
  id: number;
  file_path: string;
  content: string;
};

export type AuditEvent = {
  id: number;
  application_id: number | null;
  agent_name: string;
  action: string;
  decision: string;
  input_source: string | null;
  user_approved: boolean | null;
  created_at: string;
};

export type DiscoveryRunResponse = {
  source: string;
  created: number;
  duplicates: number;
  jobs: Array<{
    job: Job;
    is_duplicate: boolean;
    duplicate_of_job_id: number | null;
    match_report: MatchReport | null;
  }>;
};

export type FormFieldMapping = {
  field_label: string;
  value: string;
  source: string;
  requires_review: boolean;
};

export type AutomationPackage = {
  application_id: number;
  stage: string;
  portal_url: string | null;
  automation_level: string;
  field_mappings: FormFieldMapping[];
  upload_document_ids: number[];
  stop_conditions: string[];
  manual_takeover_required: boolean;
  submission_allowed: boolean;
};

export type ScreeningAnswer = {
  question: string;
  answer: string;
  source: string;
  requires_review: boolean;
};

export type ScreeningAnswerResponse = {
  application_id: number;
  answers: ScreeningAnswer[];
};

export type EmailScanResponse = {
  application_id: number;
  detected_stage: string;
  confidence: number;
  reasons: string[];
};

export type FollowUpDraftResponse = {
  application_id: number;
  subject: string;
  body: string;
  requires_review: boolean;
};

export function getToken() {
  if (typeof window === "undefined") {
    return null;
  }

  return window.localStorage.getItem("applypilot_token");
}

export function saveToken(token: string) {
  window.localStorage.setItem("applypilot_token", token);
}

export function clearToken() {
  window.localStorage.removeItem("applypilot_token");
}

export async function apiFetch<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const token = getToken();
  const headers = new Headers(options.headers);

  if (!headers.has("Content-Type") && options.body) {
    headers.set("Content-Type", "application/json");
  }

  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const errorText = await response.text();
    let message = errorText;
    try {
      const parsed = JSON.parse(errorText) as { detail?: string };
      message = parsed.detail ?? errorText;
    } catch {
      message = errorText;
    }
    throw new Error(message || `Request failed with ${response.status}`);
  }

  return response.json() as Promise<T>;
}
