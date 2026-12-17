"use client";
import { useRef, useState } from "react";

interface Props {
  disabled?: boolean;
  onFile: (file: File) => void;
}

const ACCEPT = "video/mp4,video/quicktime,video/webm,video/x-matroska";

export default function UploadDropzone({ disabled, onFile }: Props) {
  const input = useRef<HTMLInputElement>(null);
  const [over, setOver] = useState(false);

  const pick = (files: FileList | null) => {
    const f = files?.[0];
    if (f && f.type.startsWith("video/")) onFile(f);
  };

  return (
    <div
      role="button"
      tabIndex={0}
      aria-disabled={disabled}
      onClick={() => !disabled && input.current?.click()}
      onKeyDown={(e) => e.key === "Enter" && !disabled && input.current?.click()}
      onDragOver={(e) => { e.preventDefault(); setOver(true); }}
      onDragLeave={() => setOver(false)}
      onDrop={(e) => { e.preventDefault(); setOver(false); if (!disabled) pick(e.dataTransfer.files); }}
      className={`flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed p-10 text-center transition
        ${over ? "border-saffron bg-orange-50" : "border-orange-200 bg-white"} ${disabled ? "opacity-50" : "hover:border-saffron"}`}
    >
      <div className="text-4xl" aria-hidden>📹</div>
      <p className="mt-3 font-semibold">Drop a cooking video here</p>
      <p className="text-sm text-stone-500">or click to choose · MP4 / MOV / WebM</p>
      <input ref={input} type="file" accept={ACCEPT} hidden onChange={(e) => pick(e.target.files)} />
    </div>
  );
}
