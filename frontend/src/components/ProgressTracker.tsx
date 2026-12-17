import { PIPELINE_STEPS, stepStates } from "@/lib/format";
import type { JobStatus } from "@/lib/types";

const ICON = { done: "✓", active: "", pending: "", failed: "✕" } as const;

export default function ProgressTracker({ status, failedAt }: { status: JobStatus; failedAt?: JobStatus }) {
  const states = stepStates(status, failedAt);
  return (
    <ol className="space-y-3">
      {PIPELINE_STEPS.map((step, i) => {
        const s = states[i];
        return (
          <li key={step.status} className="flex items-center gap-3 rounded-xl bg-white p-4 shadow-sm">
            <span
              className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-sm font-bold
                ${s === "done" ? "bg-green-600 text-white" : ""}
                ${s === "active" ? "animate-pulse border-4 border-saffron" : ""}
                ${s === "pending" ? "border-2 border-stone-300 text-stone-400" : ""}
                ${s === "failed" ? "bg-red-600 text-white" : ""}`}
            >
              {ICON[s] || i + 1}
            </span>
            <div>
              <p className={`font-medium ${s === "pending" ? "text-stone-400" : ""}`}>{step.label}</p>
              <p className="text-xs text-stone-500">{step.detail}</p>
            </div>
          </li>
        );
      })}
    </ol>
  );
}
