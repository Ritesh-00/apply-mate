import type { ReactNode } from "react";
import type { JobStatus } from "../../types/api";

type BadgeTone = "neutral" | "blue" | "emerald" | "red";

const TONE_CLASSES: Record<BadgeTone, string> = {
  neutral: "border-slate-200 bg-slate-100 text-slate-700",
  blue: "border-blue-200 bg-blue-50 text-blue-700",
  emerald: "border-emerald-200 bg-emerald-50 text-emerald-700",
  red: "border-red-200 bg-red-50 text-red-700",
};

export function Badge({
  children,
  tone = "neutral",
  className = "",
}: {
  children: ReactNode;
  tone?: BadgeTone;
  className?: string;
}) {
  return (
    <span
      className={`inline-flex items-center rounded border px-2 py-0.5 text-xs font-medium ${TONE_CLASSES[tone]} ${className}`}
    >
      {children}
    </span>
  );
}

const STATUS_MAP: Record<JobStatus, { label: string; tone: BadgeTone }> = {
  new: { label: "New", tone: "neutral" },
  saved: { label: "Saved", tone: "blue" },
  applied: { label: "Applied", tone: "emerald" },
  emailed: { label: "Emailed", tone: "emerald" },
  dismissed: { label: "Dismissed", tone: "neutral" },
};

export function StatusBadge({ status }: { status: JobStatus }) {
  const cfg = STATUS_MAP[status] ?? STATUS_MAP.new;
  return <Badge tone={cfg.tone}>{cfg.label}</Badge>;
}

export function MatchScoreBadge({ score }: { score: number }) {
  const rounded = Math.round(score);
  const tone: BadgeTone = rounded >= 75 ? "emerald" : rounded >= 50 ? "blue" : "neutral";
  return (
    <Badge tone={tone} className="tabular-nums">
      {rounded}% match
    </Badge>
  );
}
