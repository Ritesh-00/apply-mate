import type { JobSearchFilters, JobStatus, MatchedJob, ResumeUploadResponse } from "../../types/api";
import { FilterBar } from "./FilterBar";
import { JobDetail } from "./JobDetail";
import { JobList } from "./JobList";
import type { AutoOutreachSettings, QuickListFilter } from "./useJobs";

interface JobsWorkspaceProps {
  resume: ResumeUploadResponse | null;
  jobs: MatchedJob[];
  allJobs: MatchedJob[];
  selectedJob: MatchedJob | null;
  onSelectJob: (jobId: string) => void;
  keyword: string;
  onKeywordChange: (value: string) => void;
  quickFilter: QuickListFilter;
  onQuickFilterChange: (next: QuickListFilter) => void;
  filters: JobSearchFilters;
  onFiltersChange: (next: JobSearchFilters) => void;
  autoOutreach: AutoOutreachSettings;
  onAutoOutreachChange: (next: AutoOutreachSettings) => void;
  onDiscover: () => void;
  onAutoEmailNow: () => void;
  discovering: boolean;
  autoEmailing: boolean;
  updatingStatusId: string | null;
  onUpdateStatus: (jobId: string, status: JobStatus) => void;
  onOpenOutreach: (job: MatchedJob) => void;
}

export function JobsWorkspace({
  resume,
  jobs,
  allJobs,
  selectedJob,
  onSelectJob,
  keyword,
  onKeywordChange,
  quickFilter,
  onQuickFilterChange,
  filters,
  onFiltersChange,
  autoOutreach,
  onAutoOutreachChange,
  onDiscover,
  onAutoEmailNow,
  discovering,
  autoEmailing,
  updatingStatusId,
  onUpdateStatus,
  onOpenOutreach,
}: JobsWorkspaceProps) {
  const eligibleEmailCount = allJobs.filter(
    (j) =>
      Boolean(j.hr_email) &&
      (j.status === "new" || j.status === "saved") &&
      j.match_score >= autoOutreach.minMatchScore,
  ).length;

  return (
    <div className="space-y-4">
      <FilterBar
        keyword={keyword}
        onKeywordChange={onKeywordChange}
        filters={filters}
        onFiltersChange={onFiltersChange}
        autoOutreach={autoOutreach}
        onAutoOutreachChange={onAutoOutreachChange}
        onDiscover={onDiscover}
        onAutoEmailNow={onAutoEmailNow}
        discovering={discovering}
        autoEmailing={autoEmailing}
        hasResume={Boolean(resume)}
        eligibleEmailCount={eligibleEmailCount}
      />

      {resume && resume.analysis.top_5_roles.length > 0 && (
        <div className="flex flex-wrap items-center gap-1.5">
          <span className="mr-1 text-xs font-medium text-slate-500">Target roles:</span>
          {resume.analysis.top_5_roles.map((role) => (
            <button
              key={role}
              type="button"
              onClick={() => onKeywordChange(keyword === role ? "" : role)}
              className={`rounded-full border px-2.5 py-0.5 text-xs font-medium transition-colors ${
                keyword === role
                  ? "border-blue-600 bg-blue-50 text-blue-700"
                  : "border-slate-200 bg-white text-slate-600 hover:bg-slate-50"
              }`}
            >
              {role}
            </button>
          ))}
        </div>
      )}

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
        <div className="lg:col-span-5">
          <JobList
            jobs={jobs}
            selectedJobId={selectedJob?.job_id ?? null}
            onSelectJob={onSelectJob}
            quickFilter={quickFilter}
            onQuickFilterChange={onQuickFilterChange}
            loading={discovering}
          />
        </div>
        <div className="lg:col-span-7">
          <div className="lg:sticky lg:top-[76px]">
            <JobDetail
              job={selectedJob}
              onUpdateStatus={onUpdateStatus}
              onOpenOutreach={onOpenOutreach}
              updatingStatusId={updatingStatusId}
            />
          </div>
        </div>
      </div>
    </div>
  );
}
