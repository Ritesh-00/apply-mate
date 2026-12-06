import { Loader2, Mail, MapPin, Search, SlidersHorizontal } from "lucide-react";
import type { EmploymentTypeFilter, JobSearchFilters, WorkModeFilter } from "../../types/api";
import type { AutoOutreachSettings } from "./useJobs";

interface FilterBarProps {
  keyword: string;
  onKeywordChange: (value: string) => void;
  filters: JobSearchFilters;
  onFiltersChange: (next: JobSearchFilters) => void;
  autoOutreach: AutoOutreachSettings;
  onAutoOutreachChange: (next: AutoOutreachSettings) => void;
  onDiscover: () => void;
  onAutoEmailNow: () => void;
  discovering: boolean;
  autoEmailing: boolean;
  hasResume: boolean;
  eligibleEmailCount: number;
}

export function FilterBar({
  keyword,
  onKeywordChange,
  filters,
  onFiltersChange,
  autoOutreach,
  onAutoOutreachChange,
  onDiscover,
  onAutoEmailNow,
  discovering,
  autoEmailing,
  hasResume,
  eligibleEmailCount,
}: FilterBarProps) {
  return (
    <div className="space-y-2.5 rounded-lg border border-slate-200 bg-white p-3">
      <div className="grid grid-cols-1 gap-2.5 md:grid-cols-12 md:items-center">
        <div className="relative md:col-span-3">
          <Search className="pointer-events-none absolute top-1/2 left-3 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            value={keyword}
            onChange={(e) => onKeywordChange(e.target.value)}
            placeholder="Filter title, company, or skill"
            className="w-full rounded-md border border-slate-300 bg-white py-2 pr-3 pl-9 text-sm text-slate-900 placeholder:text-slate-400 outline-none focus:border-blue-600 focus:ring-2 focus:ring-blue-600/15"
          />
        </div>

        <div className="md:col-span-2">
          <select
            aria-label="Employment type"
            value={filters.employment_type}
            onChange={(e) =>
              onFiltersChange({ ...filters, employment_type: e.target.value as EmploymentTypeFilter })
            }
            className="w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 outline-none focus:border-blue-600 focus:ring-2 focus:ring-blue-600/15"
          >
            <option value="both">Jobs & Internships</option>
            <option value="job">Full-time Jobs</option>
            <option value="internship">Internships</option>
          </select>
        </div>

        <div className="md:col-span-2">
          <select
            aria-label="Work mode"
            value={filters.work_mode}
            onChange={(e) =>
              onFiltersChange({ ...filters, work_mode: e.target.value as WorkModeFilter })
            }
            className="w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 outline-none focus:border-blue-600 focus:ring-2 focus:ring-blue-600/15"
          >
            <option value="any">Any Work Mode</option>
            <option value="remote">Remote</option>
            <option value="hybrid">Hybrid</option>
            <option value="onsite">On-site</option>
          </select>
        </div>

        <div className="relative md:col-span-2">
          <MapPin className="pointer-events-none absolute top-1/2 left-3 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            value={filters.location ?? ""}
            onChange={(e) =>
              onFiltersChange({ ...filters, location: e.target.value.trim() ? e.target.value : null })
            }
            placeholder="Location (e.g. India)"
            className="w-full rounded-md border border-slate-300 bg-white py-2 pr-3 pl-9 text-sm text-slate-900 placeholder:text-slate-400 outline-none focus:border-blue-600 focus:ring-2 focus:ring-blue-600/15"
          />
        </div>

        <div className="relative md:col-span-1">
          <SlidersHorizontal className="pointer-events-none absolute top-1/2 left-2.5 h-3.5 w-3.5 -translate-y-1/2 text-slate-400 md:hidden" />
          <input
            type="number"
            min={0}
            value={filters.min_salary ?? ""}
            onChange={(e) =>
              onFiltersChange({
                ...filters,
                min_salary: e.target.value ? Number(e.target.value) : null,
              })
            }
            placeholder="Min pay"
            title="Minimum salary"
            className="w-full rounded-md border border-slate-300 bg-white px-2.5 py-2 text-sm text-slate-900 placeholder:text-slate-400 outline-none focus:border-blue-600 focus:ring-2 focus:ring-blue-600/15"
          />
        </div>

        <div className="md:col-span-2">
          <button
            type="button"
            disabled={discovering || !hasResume}
            onClick={onDiscover}
            title={!hasResume ? "Upload a resume first to discover matching jobs" : "Search across job boards"}
            className="flex w-full items-center justify-center gap-2 rounded-md bg-blue-600 px-3 py-2 text-sm font-medium text-white transition-colors hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-slate-300 disabled:text-slate-500"
          >
            {discovering && <Loader2 className="h-4 w-4 animate-spin" />}
            <span>{discovering ? "Searching..." : "Discover Jobs"}</span>
          </button>
        </div>
      </div>

      {/* Auto-Outreach Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-2.5 text-xs text-slate-600">
        <div className="flex flex-wrap items-center gap-4">
          <label className="inline-flex cursor-pointer items-center gap-2 font-medium text-slate-700">
            <input
              type="checkbox"
              checked={autoOutreach.enabled}
              onChange={(e) =>
                onAutoOutreachChange({ ...autoOutreach, enabled: e.target.checked })
              }
              className="h-4 w-4 rounded border-slate-300 text-blue-600 focus:ring-blue-600"
            />
            <span>Auto-send JD-tailored email when HR email is found</span>
          </label>

          <label className="inline-flex cursor-pointer items-center gap-1.5">
            <span>Min match</span>
            <select
              aria-label="Minimum match score for auto email"
              value={autoOutreach.minMatchScore}
              onChange={(e) =>
                onAutoOutreachChange({ ...autoOutreach, minMatchScore: Number(e.target.value) })
              }
              className="rounded border border-slate-200 bg-white px-2 py-1 text-xs text-slate-800 outline-none focus:border-blue-600"
            >
              <option value={0}>Any</option>
              <option value={55}>55%+</option>
              <option value={70}>70%+</option>
              <option value={80}>80%+</option>
            </select>
          </label>

          <label className="inline-flex cursor-pointer items-center gap-1.5">
            <span>Max emails</span>
            <select
              aria-label="Maximum emails per run"
              value={autoOutreach.maxEmails}
              onChange={(e) =>
                onAutoOutreachChange({ ...autoOutreach, maxEmails: Number(e.target.value) })
              }
              className="rounded border border-slate-200 bg-white px-2 py-1 text-xs text-slate-800 outline-none focus:border-blue-600"
            >
              <option value={3}>3</option>
              <option value={5}>5</option>
              <option value={10}>10</option>
            </select>
          </label>

          <label className="inline-flex cursor-pointer items-center gap-1.5">
            <input
              type="checkbox"
              checked={autoOutreach.dryRun}
              onChange={(e) =>
                onAutoOutreachChange({ ...autoOutreach, dryRun: e.target.checked })
              }
              className="h-3.5 w-3.5 rounded border-slate-300 text-blue-600 focus:ring-blue-600"
            />
            <span>Dry run</span>
          </label>
        </div>

        <button
          type="button"
          disabled={autoEmailing || !hasResume || eligibleEmailCount === 0}
          onClick={onAutoEmailNow}
          className="inline-flex items-center gap-1.5 rounded-md border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-medium text-slate-700 transition-colors hover:bg-slate-100 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {autoEmailing ? (
            <Loader2 className="h-3.5 w-3.5 animate-spin text-blue-600" />
          ) : (
            <Mail className="h-3.5 w-3.5 text-blue-600" />
          )}
          <span>
            {autoEmailing
              ? "Sending..."
              : `Auto-Email Eligible (${eligibleEmailCount})`}
          </span>
        </button>
      </div>
    </div>
  );
}
