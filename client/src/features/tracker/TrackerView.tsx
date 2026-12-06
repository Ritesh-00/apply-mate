import { useMemo, useState } from "react";
import { ExternalLink, Mail, Search } from "lucide-react";
import { MatchScoreBadge, StatusBadge } from "../../components/ui/Badge";
import { EmptyState } from "../../components/ui/EmptyState";
import type { JobStatus, MatchedJob } from "../../types/api";

interface TrackerViewProps {
  jobs: MatchedJob[];
  onUpdateStatus: (jobId: string, status: JobStatus) => void;
  onOpenOutreach: (job: MatchedJob) => void;
  onInspectJob: (jobId: string) => void;
  updatingStatusId: string | null;
}

const STATUS_TABS: { id: "all" | JobStatus; label: string }[] = [
  { id: "all", label: "All" },
  { id: "new", label: "New" },
  { id: "saved", label: "Saved" },
  { id: "emailed", label: "Emailed" },
  { id: "applied", label: "Applied" },
  { id: "dismissed", label: "Dismissed" },
];

export function TrackerView({
  jobs,
  onUpdateStatus,
  onOpenOutreach,
  onInspectJob,
  updatingStatusId,
}: TrackerViewProps) {
  const [statusFilter, setStatusFilter] = useState<"all" | JobStatus>("all");
  const [query, setQuery] = useState("");

  const counts = useMemo(() => {
    const map: Record<string, number> = { all: jobs.length };
    for (const job of jobs) {
      map[job.status] = (map[job.status] ?? 0) + 1;
    }
    return map;
  }, [jobs]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return jobs.filter((job) => {
      if (statusFilter !== "all" && job.status !== statusFilter) return false;
      if (!q) return true;
      return (
        job.job_title.toLowerCase().includes(q) ||
        job.company_name.toLowerCase().includes(q) ||
        job.location.toLowerCase().includes(q)
      );
    });
  }, [jobs, statusFilter, query]);

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-200 bg-white p-3">
        <div className="flex flex-wrap items-center gap-1">
          {STATUS_TABS.map((tab) => (
            <button
              key={tab.id}
              type="button"
              onClick={() => setStatusFilter(tab.id)}
              className={`inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium transition-colors ${
                statusFilter === tab.id
                  ? "bg-slate-900 text-white"
                  : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
              }`}
            >
              <span>{tab.label}</span>
              <span className="tabular-nums opacity-75">{counts[tab.id] ?? 0}</span>
            </button>
          ))}
        </div>

        <div className="relative w-full sm:w-64">
          <Search className="pointer-events-none absolute top-1/2 left-3 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search tracked jobs"
            className="w-full rounded-md border border-slate-300 bg-white py-1.5 pr-3 pl-9 text-sm text-slate-900 outline-none focus:border-blue-600 focus:ring-2 focus:ring-blue-600/15"
          />
        </div>
      </div>

      <div className="overflow-hidden rounded-lg border border-slate-200 bg-white">
        {filtered.length === 0 ? (
          <EmptyState
            title="No applications in this view"
            description="Discovered jobs are automatically stored here so duplicates are never re-fetched."
          />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full border-collapse text-left">
              <thead>
                <tr className="border-b border-slate-200 bg-slate-50 text-xs font-semibold uppercase tracking-wide text-slate-500">
                  <th className="px-4 py-3">Role & Company</th>
                  <th className="px-4 py-3">Location</th>
                  <th className="px-4 py-3">Match</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-sm">
                {filtered.map((job) => (
                  <tr key={job.job_id} className="hover:bg-slate-50/70">
                    <td className="px-4 py-3">
                      <button
                        type="button"
                        onClick={() => onInspectJob(job.job_id)}
                        className="text-left font-medium text-slate-900 hover:text-blue-600"
                      >
                        {job.job_title}
                      </button>
                      <div className="text-xs text-slate-500">{job.company_name}</div>
                    </td>

                    <td className="px-4 py-3 text-xs text-slate-600">
                      <div>{job.location}</div>
                      {job.work_mode !== "unknown" && (
                        <div className="capitalize text-slate-400">{job.work_mode}</div>
                      )}
                    </td>

                    <td className="px-4 py-3">
                      <MatchScoreBadge score={job.match_score} />
                    </td>

                    <td className="px-4 py-3">
                      <div className="flex items-center gap-2">
                        <StatusBadge status={job.status} />
                        <select
                          aria-label={`Change status for ${job.job_title}`}
                          disabled={updatingStatusId === job.job_id}
                          value={job.status}
                          onChange={(e) => onUpdateStatus(job.job_id, e.target.value as JobStatus)}
                          className="rounded border border-slate-200 bg-white px-2 py-1 text-xs text-slate-700 outline-none focus:border-blue-600"
                        >
                          <option value="new">New</option>
                          <option value="saved">Saved</option>
                          <option value="emailed">Emailed</option>
                          <option value="applied">Applied</option>
                          <option value="dismissed">Dismissed</option>
                        </select>
                      </div>
                    </td>

                    <td className="px-4 py-3 text-right">
                      <div className="inline-flex items-center gap-2">
                        {job.hr_email && (
                          <button
                            type="button"
                            onClick={() => onOpenOutreach(job)}
                            className="inline-flex items-center gap-1 rounded border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-slate-50"
                          >
                            <Mail className="h-3.5 w-3.5 text-blue-600" />
                            <span>Email</span>
                          </button>
                        )}
                        <a
                          href={job.apply_link}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="inline-flex items-center gap-1 rounded border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-slate-50"
                        >
                          <span>Apply</span>
                          <ExternalLink className="h-3.5 w-3.5 text-slate-400" />
                        </a>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
