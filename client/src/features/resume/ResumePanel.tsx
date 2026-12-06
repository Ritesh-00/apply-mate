import { useRef, useState, type DragEvent } from "react";
import { ArrowUpRight, CheckSquare, FileText, Loader2, Square, Upload } from "lucide-react";
import { ApiError } from "../../api/client";
import { Badge } from "../../components/ui/Badge";
import type { ResumeUploadResponse } from "../../types/api";

interface ResumePanelProps {
  resume: ResumeUploadResponse | null;
  uploading: boolean;
  onUpload: (file: File) => Promise<void>;
  onSelectRole: (role: string) => void;
}

export function ResumePanel({ resume, uploading, onUpload, onSelectRole }: ResumePanelProps) {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [dragging, setDragging] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [checkedTips, setCheckedTips] = useState<Record<number, boolean>>({});

  async function handleFile(file: File | undefined) {
    if (!file) return;
    if (!file.name.toLowerCase().endsWith(".pdf")) {
      setError("Please select a PDF file.");
      return;
    }
    setError(null);
    try {
      await onUpload(file);
      setCheckedTips({});
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to upload resume.");
    }
  }

  function onDrop(e: DragEvent<HTMLDivElement>) {
    e.preventDefault();
    setDragging(false);
    void handleFile(e.dataTransfer.files?.[0]);
  }

  return (
    <div className="space-y-6">
      <div
        onDragOver={(e) => {
          e.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={onDrop}
        className={`rounded-lg border-2 border-dashed bg-white p-6 transition-colors ${
          dragging ? "border-blue-500 bg-blue-50/40" : "border-slate-300"
        }`}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".pdf,application/pdf"
          className="hidden"
          onChange={(e) => void handleFile(e.target.files?.[0])}
        />

        <div className="flex flex-col items-center justify-between gap-4 sm:flex-row">
          <div className="flex items-start gap-3">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-md border border-slate-200 bg-slate-50">
              <FileText className="h-5 w-5 text-slate-600" />
            </div>
            <div>
              <h2 className="text-[15px] font-semibold text-slate-900">
                {resume ? `Active Resume: ${resume.filename}` : "Upload your resume (PDF)"}
              </h2>
              <p className="mt-0.5 text-sm text-slate-600">
                {resume
                  ? "Upload a newer version anytime to refresh target roles, skills, and vector embeddings."
                  : "Drag and drop your PDF resume here, or browse from your computer to extract roles and match jobs."}
              </p>
            </div>
          </div>

          <button
            type="button"
            disabled={uploading}
            onClick={() => inputRef.current?.click()}
            className="inline-flex shrink-0 items-center gap-2 rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-blue-700 disabled:opacity-60"
          >
            {uploading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Upload className="h-4 w-4" />}
            <span>{uploading ? "Analyzing..." : resume ? "Replace PDF" : "Upload PDF"}</span>
          </button>
        </div>

        {error && (
          <div className="mt-4 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-xs font-medium text-red-700">
            {error}
          </div>
        )}
      </div>

      {resume && (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          <div className="space-y-6 lg:col-span-7">
            <section className="rounded-lg border border-slate-200 bg-white p-5">
              <div className="flex items-center justify-between">
                <h3 className="text-[15px] font-semibold text-slate-900">Candidate Profile Summary</h3>
                <Badge className="capitalize">{resume.analysis.experience_level} level</Badge>
              </div>
              <p className="mt-2 text-sm leading-relaxed text-slate-700">{resume.analysis.summary}</p>
            </section>

            <section className="rounded-lg border border-slate-200 bg-white p-5">
              <h3 className="text-[15px] font-semibold text-slate-900">Top Target Roles</h3>
              <p className="mt-0.5 text-xs text-slate-500">
                Click a role to filter matching jobs in your workspace.
              </p>
              <div className="mt-3 flex flex-wrap gap-2">
                {resume.analysis.top_5_roles.map((role) => (
                  <button
                    key={role}
                    type="button"
                    onClick={() => onSelectRole(role)}
                    className="inline-flex items-center gap-1.5 rounded-md border border-slate-200 bg-slate-50 px-3 py-1.5 text-sm font-medium text-slate-800 transition-colors hover:border-blue-300 hover:bg-blue-50 hover:text-blue-700"
                  >
                    <span>{role}</span>
                    <ArrowUpRight className="h-3.5 w-3.5 text-slate-400" />
                  </button>
                ))}
              </div>
            </section>

            <section className="rounded-lg border border-slate-200 bg-white p-5">
              <h3 className="text-[15px] font-semibold text-slate-900">
                Extracted Skills ({resume.analysis.skills.length})
              </h3>
              <div className="mt-3 flex flex-wrap gap-1.5">
                {resume.analysis.skills.map((skill) => (
                  <Badge key={skill} className="bg-white">
                    {skill}
                  </Badge>
                ))}
              </div>
            </section>
          </div>

          <section className="rounded-lg border border-slate-200 bg-white p-5 lg:col-span-5">
            <h3 className="text-[15px] font-semibold text-slate-900">Recommended Resume Improvements</h3>
            <p className="mt-0.5 text-xs text-slate-500">
              Track items as you refine your resume for ATS and hiring managers.
            </p>

            {resume.analysis.improvements.length === 0 ? (
              <p className="mt-4 text-sm text-slate-500">No improvement suggestions returned.</p>
            ) : (
              <ul className="mt-4 space-y-2.5">
                {resume.analysis.improvements.map((tip, idx) => {
                  const done = Boolean(checkedTips[idx]);
                  return (
                    <li key={idx}>
                      <button
                        type="button"
                        onClick={() => setCheckedTips((prev) => ({ ...prev, [idx]: !prev[idx] }))}
                        className={`flex w-full items-start gap-2.5 rounded-md border p-3 text-left text-sm transition-colors ${
                          done
                            ? "border-slate-200 bg-slate-50 text-slate-400 line-through"
                            : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
                        }`}
                      >
                        {done ? (
                          <CheckSquare className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" />
                        ) : (
                          <Square className="mt-0.5 h-4 w-4 shrink-0 text-slate-400" />
                        )}
                        <span className="leading-snug">{tip}</span>
                      </button>
                    </li>
                  );
                })}
              </ul>
            )}
          </section>
        </div>
      )}
    </div>
  );
}
