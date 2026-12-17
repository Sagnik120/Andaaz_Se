import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "Andaaz Se — dadi's recipes, decoded",
  description: "Turn a cooking video's running commentary into a recipe a first-timer can follow.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen font-sans antialiased">
        <header className="border-b border-orange-100 bg-white/70 backdrop-blur">
          <div className="mx-auto flex max-w-4xl items-center justify-between px-4 py-3">
            <Link href="/" className="text-xl font-bold text-saffron-dark">
              Andaaz Se <span aria-hidden>🥕</span>
            </Link>
            <span className="text-xs text-stone-500">Built on AWS · S3 · Transcribe · Strands Agents</span>
          </div>
        </header>
        <main className="mx-auto max-w-4xl px-4 py-8">{children}</main>
      </body>
    </html>
  );
}
