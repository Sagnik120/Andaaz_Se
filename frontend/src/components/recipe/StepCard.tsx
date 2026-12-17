import { mmss } from "@/lib/format";
import type { RecipeStep } from "@/lib/types";

export default function StepCard({ step, onWatch }: { step: RecipeStep; onWatch: (start: number) => void }) {
  return (
    <article className="overflow-hidden rounded-2xl bg-white shadow-sm sm:flex">
      {step.frame_url && (
        // eslint-disable-next-line @next/next/no-img-element
        <img src={step.frame_url} alt={`Frame at ${mmss(step.frame_timestamp)}`}
             className="h-44 w-full object-cover sm:h-auto sm:w-56" />
      )}
      <div className="flex-1 p-4">
        <div className="flex items-center justify-between">
          <h3 className="font-semibold">Step {step.number}</h3>
          {step.duration_hint && <span className="text-xs text-stone-500">⏱ {step.duration_hint}</span>}
        </div>
        <p className="mt-1 text-lg">{step.instruction}</p>
        {step.visual_cue && (
          <p className="mt-2 rounded-lg bg-orange-50 p-2 text-sm">👀 {step.visual_cue}</p>
        )}
        {step.original_quote && (
          <p className="mt-2 text-sm italic text-stone-500">Dadi said: “{step.original_quote}”</p>
        )}
        <button onClick={() => onWatch(step.start)}
                className="mt-3 rounded-full bg-saffron px-3 py-1 text-sm font-medium text-white hover:bg-saffron-dark">
          ▶ Watch 5s clip ({mmss(step.start)})
        </button>
      </div>
    </article>
  );
}
