"use client";
import { useRouter } from "next/navigation";
import { useState } from "react";
import UploadDropzone from "@/components/UploadDropzone";
import { createJob, startJob, startSampleJob, uploadFile } from "@/lib/api";

export default function HomePage() {
  const router = useRouter();
  const [busy, setBusy] = useState(false);
  const [progress, setProgress] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  const run = async (fn: () => Promise<string>) => {
    setBusy(true); setError(null);
    try { router.push(`/recipe/${await fn()}`); }
    catch (e) { setError((e as Error).message); setBusy(false); setProgress(null); }
  };

  const onFile = (file: File) => run(async () => {
    const { job_id, upload } = await createJob(file);
    await uploadFile(upload, file, setProgress);
    await startJob(job_id);
    return job_id;
  });

  return (
    <div className="space-y-8">
      <section className="text-center">
        <h1 className="text-4xl font-bold leading-tight">
          “Thoda sa ghee, <span className="text-saffron">andaaz se</span>…”
        </h1>
        <p className="mx-auto mt-3 max-w-xl text-stone-600">
          Record your dadi making her winter gajar ka halwa. We turn her running commentary into a step-by-step
          recipe a first-timer can follow, with the picture of how it should look at each step.
        </p>
      </section>

      <UploadDropzone disabled={busy} onFile={onFile} />
      {progress !== null && (
        <div className="h-2 overflow-hidden rounded-full bg-orange-100">
          <div className="h-full bg-saffron transition-all" style={{ width: `${progress}%` }} />
        </div>
      )}

      <div className="text-center">
        <button disabled={busy} onClick={() => run(async () => (await startSampleJob()).job_id)}
                className="rounded-full bg-saffron px-6 py-3 font-semibold text-white shadow hover:bg-saffron-dark disabled:opacity-50">
          🥕 Try the sample Gajar ka Halwa video
        </button>
        <p className="mt-2 text-xs text-stone-500">No upload needed. Good for a quick look.</p>
      </div>

      {error && <p className="rounded-lg bg-red-50 p-3 text-center text-red-700">⚠ {error}</p>}
    </div>
  );
}
