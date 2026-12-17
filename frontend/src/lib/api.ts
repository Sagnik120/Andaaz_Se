import type { Job, UploadTarget } from "./types";

export const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, "");

async function json<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let msg = `${res.status} ${res.statusText}`;
    try { msg = (await res.json()).detail ?? msg; } catch {}
    throw new Error(msg);
  }
  return res.json() as Promise<T>;
}

export async function createJob(file: File): Promise<{ job_id: string; upload: UploadTarget }> {
  const res = await fetch(`${API_URL}/api/jobs`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ filename: file.name, content_type: file.type || "video/mp4" }),
  });
  return json(res);
}

/** PUT the file straight to S3 (presigned URL) or to the local backend, with progress. */
export function uploadFile(target: UploadTarget, file: File, onProgress?: (pct: number) => void): Promise<void> {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open(target.method || "PUT", target.url);
    Object.entries(target.headers || {}).forEach(([k, v]) => xhr.setRequestHeader(k, v));
    xhr.upload.onprogress = (e) => e.lengthComputable && onProgress?.(Math.round((e.loaded / e.total) * 100));
    xhr.onload = () => (xhr.status < 300 ? resolve() : reject(new Error(`Upload failed (${xhr.status})`)));
    xhr.onerror = () => reject(new Error("Upload failed (network/CORS)"));
    xhr.send(file);
  });
}

export async function startJob(jobId: string): Promise<Job> {
  return json(await fetch(`${API_URL}/api/jobs/${jobId}/start`, { method: "POST" }));
}

export async function startSampleJob(): Promise<Job> {
  return json(await fetch(`${API_URL}/api/jobs/sample`, { method: "POST" }));
}

export async function getJob(jobId: string): Promise<Job> {
  return json(await fetch(`${API_URL}/api/jobs/${jobId}`, { cache: "no-store" }));
}
