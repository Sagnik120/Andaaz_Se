import { mmss } from "@/lib/format";
import type { Ingredient } from "@/lib/types";

const BADGE = {
  high: "bg-green-100 text-green-800",
  medium: "bg-amber-100 text-amber-800",
  low: "bg-orange-100 text-orange-800",
} as const;
const LABEL = { high: "said exactly", medium: "estimated", low: "andaaz se" } as const;

export default function IngredientList({ items, onSeek }: { items: Ingredient[]; onSeek: (t: number) => void }) {
  return (
    <ul className="divide-y divide-orange-100 rounded-2xl bg-white shadow-sm">
      {items.map((ing) => (
        <li key={ing.name} className="flex flex-wrap items-start justify-between gap-2 p-4">
          <div>
            <p className="font-semibold">
              {ing.name} <span className="font-normal text-stone-500">— {ing.quantity}</span>
            </p>
            {(ing.original_phrase || ing.note) && (
              <p className="mt-0.5 text-sm text-stone-500">
                {ing.original_phrase && <>Said: <em>“{ing.original_phrase}”</em>. </>}
                {ing.note}
              </p>
            )}
          </div>
          <div className="flex items-center gap-2">
            <span className={`rounded-full px-2 py-0.5 text-xs ${BADGE[ing.confidence]}`}>{LABEL[ing.confidence]}</span>
            {ing.source_timestamp != null && (
              <button onClick={() => onSeek(ing.source_timestamp!)} className="text-xs text-saffron-dark underline">
                {mmss(ing.source_timestamp)}
              </button>
            )}
          </div>
        </li>
      ))}
    </ul>
  );
}
