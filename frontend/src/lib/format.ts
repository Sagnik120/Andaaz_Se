import type { JobStatus } from "./types";

/** 78.4 -> "1:18" */
export function mmss(seconds: number | null | undefined): string {
  const s = Math.max(0, Math.round(seconds ?? 0));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}

export const PIPELINE_STEPS: { status: JobStatus; label: string; detail: string }[] = [
  { status: "UPLOADED", label: "Uploading video", detail: "Amazon S3" },
  { status: "TRANSCRIBING", label: "Transcribing Hindi / English audio", detail: "Amazon Transcribe" },
  { status: "EXTRACTING_FRAMES", label: "Extracting visual cues", detail: "FFmpeg keyframes" },
  { status: "BUILDING_RECIPE", label: "Building the recipe", detail: "Strands Agent" },
];

export type StepState = "done" | "active" | "pending" | "failed";

/** State of each tracker step for the current job status. */
export function stepStates(status: JobStatus, failedAt?: JobStatus): StepState[] {
  if (status === "DONE") return PIPELINE_STEPS.map(() => "done");
  const order = PIPELINE_STEPS.map((s) => s.status);
  if (status === "FAILED") {
    const idx = failedAt ? order.indexOf(failedAt) : 0;
    return order.map((_, i) => (i < idx ? "done" : i === idx ? "failed" : "pending"));
  }
  const idx = status === "PENDING_UPLOAD" ? 0 : order.indexOf(status);
  return order.map((_, i) => (i < idx ? "done" : i === idx ? "active" : "pending"));
}

export function isTerminal(status: JobStatus): boolean {
  return status === "DONE" || status === "FAILED";
}
