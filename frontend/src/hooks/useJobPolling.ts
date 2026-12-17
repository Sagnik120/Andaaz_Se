"use client";
import { useEffect, useRef, useState } from "react";
import { getJob } from "@/lib/api";
import { isTerminal } from "@/lib/format";
import type { Job, JobStatus } from "@/lib/types";

/** Polls the job every `intervalMs` until DONE/FAILED. Remembers the last non-failed status. */
export function useJobPolling(jobId: string, intervalMs = 3000) {
  const [job, setJob] = useState<Job | null>(null);
  const [error, setError] = useState<string | null>(null);
  const lastActive = useRef<JobStatus | undefined>(undefined);

  useEffect(() => {
    let cancelled = false;
    let timer: ReturnType<typeof setTimeout>;
    const tick = async () => {
      try {
        const j = await getJob(jobId);
        if (cancelled) return;
        if (j.status !== "FAILED") lastActive.current = j.status;
        setJob(j);
        setError(null);
        if (!isTerminal(j.status)) timer = setTimeout(tick, intervalMs);
      } catch (e) {
        if (cancelled) return;
        setError((e as Error).message);
        timer = setTimeout(tick, intervalMs * 2);
      }
    };
    tick();
    return () => { cancelled = true; clearTimeout(timer); };
  }, [jobId, intervalMs]);

  return { job, error, lastActiveStatus: lastActive.current };
}
