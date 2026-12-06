import { useEffect, useState, type FormEvent } from "react";
import { Loader2, Paperclip, RefreshCw, Send, X } from "lucide-react";
import { ApiError, outreachApi } from "../../api/client";
import type { EmailDraft, MatchedJob } from "../../types/api";

interface OutreachModalProps {
  job: MatchedJob;
  candidateName: string;
  resumeFilename: string | null;
  onClose: () => void;
  onSent: (jobId: string, message: string) => void;
}

export function OutreachModal({
  job,
  candidateName,
  resumeFilename,
  onClose,
  onSent,
}: OutreachModalProps) {
  const [draft, setDraft] = useState<EmailDraft>({
    job_id: job.job_id,
    recipient_email: job.hr_email ?? "",
    subject: `Application: ${job.job_title} at ${job.company_name}`,
    body: "",
  });
  const [drafting, setDrafting] = useState(true);
  const [sending, setSending] = useState(false);
  const [dryRun, setDryRun] = useState(false);
  const [attachResume, setAttachResume] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function generateDraft() {
    setDrafting(true);
    setError(null);
    try {
      const res = await outreachApi.draft(job.job_id, candidateName);
      setDraft(res);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not generate email draft.");
    } finally {
      setDrafting(false);
    }
  }

  useEffect(() => {
    void generateDraft();
    function handleKey(e: KeyboardEvent) {
      if (e.key === "Escape") onClose();
    }
    window.addEventListener("keydown", handleKey);
    return () => window.removeEventListener("keydown", handleKey);
  }, [job.job_id]);

  async function handleSend(e: FormEvent) {
    e.preventDefault();
    setSending(true);
    setError(null);
    try {
      const res = await outreachApi.send(draft, dryRun, attachResume);
      const attachedText = res.attachment ? ` with ${res.attachment}` : "";
      const label =
        res.status === "dry_run"
          ? `Dry run completed for ${res.recipient}${attachedText}`
          : `Email sent to ${res.recipient}${attachedText}`;
      onSent(job.job_id, label);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to send email.");
    } finally {
      setSending(false);
    }
  }

  const wordCount = draft.body.trim() ? draft.body.trim().split(/\s+/).length : 0;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 p-4"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className="w-full max-w-2xl rounded-lg border border-slate-200 bg-white shadow-lg">
        <div className="flex items-center justify-between border-b border-slate-200 px-5 py-3.5">
          <div>
            <h2 className="text-[15px] font-semibold text-slate-900">
              Outreach Email — {job.company_name}
            </h2>
            <p className="text-xs text-slate-500">{job.job_title}</p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close modal"
            className="rounded p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <form onSubmit={handleSend} className="space-y-4 p-5">
          {error && (
            <div className="rounded-md border border-red-200 bg-red-50 px-3 py-2 text-xs font-medium text-red-700">
              {error}
            </div>
          )}

          {drafting ? (
            <div className="flex h-56 flex-col items-center justify-center gap-2 text-sm text-slate-600">
              <Loader2 className="h-5 w-5 animate-spin text-blue-600" />
              <span>Drafting tailored email from your resume...</span>
            </div>
          ) : (
            <>
              <div>
                <label htmlFor="outreach-to" className="mb-1 block text-xs font-medium text-slate-700">
                  Recipient email
                </label>
                <input
                  id="outreach-to"
                  type="email"
                  required
                  value={draft.recipient_email}
                  onChange={(e) => setDraft({ ...draft, recipient_email: e.target.value })}
                  className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm text-slate-900 outline-none focus:border-blue-600 focus:ring-2 focus:ring-blue-600/15"
                />
              </div>

              <div>
                <label htmlFor="outreach-subject" className="mb-1 block text-xs font-medium text-slate-700">
                  Subject
                </label>
                <input
                  id="outreach-subject"
                  type="text"
                  required
                  minLength={3}
                  maxLength={150}
                  value={draft.subject}
                  onChange={(e) => setDraft({ ...draft, subject: e.target.value })}
                  className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm text-slate-900 outline-none focus:border-blue-600 focus:ring-2 focus:ring-blue-600/15"
                />
              </div>

              <div>
                <div className="mb-1 flex items-center justify-between">
                  <label htmlFor="outreach-body" className="text-xs font-medium text-slate-700">
                    Message body
                  </label>
                  <span className="text-xs tabular-nums text-slate-500">{wordCount} words</span>
                </div>
                <textarea
                  id="outreach-body"
                  rows={8}
                  required
                  minLength={20}
                  value={draft.body}
                  onChange={(e) => setDraft({ ...draft, body: e.target.value })}
                  className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm leading-relaxed text-slate-900 outline-none focus:border-blue-600 focus:ring-2 focus:ring-blue-600/15"
                />
              </div>

              <label className="inline-flex cursor-pointer items-center gap-2 rounded-md border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-700">
                <input
                  type="checkbox"
                  checked={attachResume}
                  disabled={!resumeFilename}
                  onChange={(e) => setAttachResume(e.target.checked)}
                  className="h-4 w-4 rounded border-slate-300 text-blue-600 focus:ring-blue-600"
                />
                <Paperclip className="h-3.5 w-3.5 text-slate-500" />
                <span>
                  {resumeFilename
                    ? `Attach uploaded resume (${resumeFilename})`
                    : "No uploaded resume found to attach"}
                </span>
              </label>
            </>
          )}

          <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-3">
            <label className="inline-flex cursor-pointer items-center gap-2 text-xs text-slate-600">
              <input
                type="checkbox"
                checked={dryRun}
                onChange={(e) => setDryRun(e.target.checked)}
                className="h-4 w-4 rounded border-slate-300 text-blue-600 focus:ring-blue-600"
              />
              <span>Dry run (test workflow without sending via SMTP)</span>
            </label>

            <div className="flex items-center gap-2">
              <button
                type="button"
                disabled={drafting || sending}
                onClick={generateDraft}
                className="inline-flex items-center gap-1.5 rounded-md border border-slate-200 bg-white px-3 py-2 text-xs font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50"
              >
                <RefreshCw className="h-3.5 w-3.5" />
                <span>Regenerate</span>
              </button>

              <button
                type="submit"
                disabled={drafting || sending}
                className="inline-flex items-center gap-1.5 rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-60"
              >
                {sending ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
                <span>{dryRun ? "Run Dry Test" : "Send Email"}</span>
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
}
