"use client";
import Link from "next/link";
import { use } from "react";
import ProgressTracker from "@/components/ProgressTracker";
import RecipeView from "@/components/recipe/RecipeView";
import { useJobPolling } from "@/hooks/useJobPolling";

export default function RecipePage({ params }: { params: Promise<{ jobId: string }> }) {
  const { jobId } = use(params);
  const { job, error, lastActiveStatus } = useJobPolling(jobId);

  if (!job) {
    return <p className="text-center text-stone-500">{error ? `⚠ ${error}` : "Loading…"}</p>;
  }

  if (job.status === "DONE" && job.recipe) {
    return <RecipeView recipe={job.recipe} videoUrl={job.video_url} />;
  }

  return (
    <div className="mx-auto max-w-md space-y-6">
      <h1 className="text-center text-2xl font-bold">
        {job.status === "FAILED" ? "Something went wrong" : "Cooking up your recipe…"}
      </h1>
      <ProgressTracker status={job.status} failedAt={lastActiveStatus} />
      {job.status === "FAILED" && (
        <div className="space-y-3 text-center">
          <p className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{job.error}</p>
          <Link href="/" className="text-saffron-dark underline">Try another video</Link>
        </div>
      )}
    </div>
  );
}
