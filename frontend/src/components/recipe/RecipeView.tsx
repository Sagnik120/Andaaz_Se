"use client";
import { useState } from "react";
import type { Recipe } from "@/lib/types";
import ClipPlayer from "./ClipPlayer";
import IngredientList from "./IngredientList";
import StepCard from "./StepCard";

export default function RecipeView({ recipe, videoUrl }: { recipe: Recipe; videoUrl?: string | null }) {
  const [clipStart, setClipStart] = useState<number | null>(null);
  const [copied, setCopied] = useState(false);

  const share = async () => {
    await navigator.clipboard.writeText(window.location.href);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="space-y-8">
      <section className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold">{recipe.title}</h1>
          {recipe.description && <p className="mt-1 text-stone-600">{recipe.description}</p>}
          <p className="mt-2 text-sm text-stone-500">
            {recipe.cook_time_minutes ? `⏱ ~${recipe.cook_time_minutes} min cooking · ` : ""}
            {recipe.ingredients.length} ingredients · {recipe.steps.length} steps
          </p>
        </div>
        <button onClick={share} className="rounded-full border border-saffron px-4 py-2 text-sm font-medium text-saffron-dark">
          {copied ? "Link copied ✓" : "🔗 Share with family"}
        </button>
      </section>

      <section>
        <h2 className="mb-3 text-xl font-semibold">Ingredients</h2>
        <IngredientList items={recipe.ingredients} onSeek={setClipStart} />
      </section>

      <section>
        <h2 className="mb-3 text-xl font-semibold">Steps</h2>
        <div className="space-y-4">
          {recipe.steps.map((s) => <StepCard key={s.number} step={s} onWatch={setClipStart} />)}
        </div>
      </section>

      {recipe.tips.length > 0 && (
        <section className="rounded-2xl bg-white p-4 text-sm text-stone-600 shadow-sm">
          {recipe.tips.map((t) => <p key={t}>💡 {t}</p>)}
        </section>
      )}

      {clipStart !== null && videoUrl && (
        <ClipPlayer src={videoUrl} start={clipStart} onClose={() => setClipStart(null)} />
      )}
    </div>
  );
}
