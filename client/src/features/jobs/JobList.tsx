import { Building2, Mail, MapPin } from "lucide-react";
import { Badge, MatchScoreBadge, StatusBadge } from "../../components/ui/Badge";
import { EmptyState } from "../../components/ui/EmptyState";
import type { MatchedJob } from "../../types/api";
import type { QuickListFilter } from "./useJobs";

interface JobListProps {
  jobs: MatchedJob[];
  selectedJobId: string | null;
  onSelectJob: (jobId: string) => void;
  quickFilter: QuickListFilter;
  onQuickFilterChange: (next: QuickListFilter) => void;
  loading: boolean;
}

export function JobList({
  jobs,
  selectedJobId,
  onSelectJob,
  quickFilter,
  onQuickFilterChange,
  loading,
}: JobListProps) {
  const quickTabs: { id: QuickListFilter; label: string }[] = [
    { id: "all", label: "All results" },
    { id: "with_email", label: "HR email available" },
    { id: "high_match", label: "75%+ match" },
  ];

  return (
    <div className="flex flex-col rounded-lg border border-slate-200 bg-white">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 px-3 py-2.5">
        <span className="text-xs font-medium text-slate-600 tabular-nums">
          {jobs.length} {jobs.length === 1 ? "position" : "positions"}
        </span>
        <div className="flex items-center gap-1">
          {quickTabs.map((tab) => (
            <button
              key={tab.id}
              type="button"
              onClick={() => onQuickFilterChange(tab.id)}
              className={`rounded px-2 py-1 text-xs font-medium transition-colors ${
                quickFilter === tab.id
                  ? "bg-blue-50 text-blue-700"
                  : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      <div className="max-h-[calc(100vh-250px)] min-h-[420px] divide-y divide-slate-100 overflow-y-auto">
        {loading ? (
          <div className="space-y-3 p-4">
            {[1, 2, 3, 4].map((idx) => (
              <div key={idx} className="animate-pulse space-y-2 rounded-md border border-slate-100 p-3">
                <div className="h-4 w-3/4 rounded bg-slate-200" />
                <div className="h-3 w-1/2 rounded bg-slate-100" />
                <div className="h-3 w-1/3 rounded bg-slate-100" />
              </div>
            ))}
          </div>
        ) : jobs.length === 0 ? (
          <EmptyState
            title="No matching jobs to show"
            description="Adjust your filters or click Discover Jobs to search across platforms."
          />
        ) : (
          jobs.map((job) => {
            const isSelected = job.job_id === selectedJobId;
            return (
              <button
                key={job.job_id}
                type="button"
                onClick={() => onSelectJob(job.job_id)}
                className={`w-full border-l-2 px-4 py-3.5 text-left transition-colors ${
                  isSelected
                    ? "border-l-blue-600 bg-blue-50/40"
                    : "border-l-transparent hover:bg-slate-50"
                }`}
              >
                <div className="flex items-start justify-between gap-2">
                  <h3 className="text-[15px] font-semibold leading-snug text-slate-900">
                    {job.job_title}
                  </h3>
                  <StatusBadge status={job.status} />
                </div>

                <div className="mt-1 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-slate-600">
                  <span className="inline-flex items-center gap-1 font-medium text-slate-700">
                    <Building2 className="h-3.5 w-3.5 text-slate-400" />
                    {job.company_name}
                  </span>
                  <span className="inline-flex items-center gap-1">
                    <MapPin className="h-3.5 w-3.5 text-slate-400" />
                    {job.location}
                  </span>
                </div>

                <div className="mt-2.5 flex flex-wrap items-center gap-1.5">
                  <MatchScoreBadge score={job.match_score} />
                  {job.work_mode !== "unknown" && (
                    <Badge className="bg-white capitalize text-slate-600">{job.work_mode}</Badge>
                  )}
                  {job.employment_type !== "unknown" && (
                    <Badge className="bg-white capitalize text-slate-600">{job.employment_type}</Badge>
                  )}
                  {job.hr_email && (
                    <Badge className="gap-1 bg-white text-slate-700">
                      <Mail className="h-3 w-3 text-blue-600" />
                      HR Email
                    </Badge>
                  )}
                </div>
              </button>
            );
          })
        )}
      </div>
    </div>
  );
}
