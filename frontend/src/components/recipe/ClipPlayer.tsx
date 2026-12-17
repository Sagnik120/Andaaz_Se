"use client";
import { useEffect, useRef } from "react";

/** Plays `seconds` of the video from `start`, then pauses. */
export default function ClipPlayer({ src, start, seconds = 5, onClose }:
  { src: string; start: number; seconds?: number; onClose: () => void }) {
  const ref = useRef<HTMLVideoElement>(null);

  useEffect(() => {
    const v = ref.current;
    if (!v) return;
    const end = start + seconds;
    const seek = () => { v.currentTime = start; v.play().catch(() => {}); };
    const stop = () => { if (v.currentTime >= end) v.pause(); };
    if (v.readyState >= 1) seek(); else v.addEventListener("loadedmetadata", seek, { once: true });
    v.addEventListener("timeupdate", stop);
    return () => { v.removeEventListener("timeupdate", stop); v.removeEventListener("loadedmetadata", seek); };
  }, [start, seconds]);

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4" onClick={onClose}>
      <div className="w-full max-w-2xl rounded-2xl bg-black p-2" onClick={(e) => e.stopPropagation()}>
        <video ref={ref} src={src} controls className="w-full rounded-xl" />
        <button onClick={onClose} className="mt-2 w-full rounded-lg bg-white/10 py-2 text-white">Close</button>
      </div>
    </div>
  );
}
