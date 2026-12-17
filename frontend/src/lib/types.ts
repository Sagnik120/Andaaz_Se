// Mirrors backend/app/models/*.py — keep in sync.
export type JobStatus =
  | "PENDING_UPLOAD" | "UPLOADED" | "TRANSCRIBING" | "EXTRACTING_FRAMES"
  | "BUILDING_RECIPE" | "DONE" | "FAILED";

export interface Ingredient {
  name: string;
  local_name?: string | null;
  quantity: string;
  original_phrase?: string | null;
  confidence: "high" | "medium" | "low";
  source_timestamp?: number | null;
  note?: string | null;
}

export interface RecipeStep {
  number: number;
  instruction: string;
  original_quote?: string | null;
  visual_cue?: string | null;
  start: number;
  end: number;
  frame_url?: string | null;
  frame_timestamp?: number | null;
  duration_hint?: string | null;
}

export interface Recipe {
  title: string;
  description?: string | null;
  servings?: string | null;
  prep_time_minutes?: number | null;
  cook_time_minutes?: number | null;
  ingredients: Ingredient[];
  steps: RecipeStep[];
  tips: string[];
  engine: string;
}

export interface Job {
  job_id: string;
  status: JobStatus;
  video_key: string;
  video_url?: string | null;
  error?: string | null;
  recipe?: Recipe | null;
  created_at: string;
  updated_at: string;
}

export interface UploadTarget {
  url: string;
  method: string;
  headers: Record<string, string>;
}
