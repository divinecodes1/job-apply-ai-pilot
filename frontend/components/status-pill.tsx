const toneByValue: Record<string, string> = {
  open: "green",
  eligible: "green",
  submitted: "green",
  offer: "green",
  approved: "green",
  approval_required: "amber",
  manual_review: "amber",
  documents_ready: "amber",
  pending: "amber",
  rejected: "red",
  closed: "red",
};

export function StatusPill({ value }: { value: string }) {
  const tone = toneByValue[value] ?? "";

  return <span className={`status-pill ${tone}`}>{value.replaceAll("_", " ")}</span>;
}
