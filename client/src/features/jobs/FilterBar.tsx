import { Loader2, MapPin, Search, SlidersHorizontal } from "lucide-react";
import type { EmploymentTypeFilter, JobSearchFilters, WorkModeFilter } from "../../types/api";

interface FilterBarProps {
  keyword: string;
  onKeywordChange: (value: string) => void;
  filters: JobSearchFilters;
  onFiltersChange: (next: JobSearchFilters) => void;
  onDiscover: () => void;
  discovering: boolean;
  hasResume: boolean;
}

export function FilterBar({
  keyword,
  onKeywordChange,
  filters,
  onFiltersChange,
  onDiscover,
  discovering,
  hasResume,
}: FilterBarProps) {
  return (
    <div className="rounded-lg border border-slate-200 bg-white p-3">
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
            title={!hasResume ? "Upload a resume first to discover matching jobs" : "Search across platforms"}
            className="flex w-full items-center justify-center gap-2 rounded-md bg-blue-600 px-3 py-2 text-sm font-medium text-white transition-colors hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-slate-300 disabled:text-slate-500"
          >
            {discovering && <Loader2 className="h-4 w-4 animate-spin" />}
            <span>{discovering ? "Searching..." : "Discover Jobs"}</span>
          </button>
        </div>
      </div>
    </div>
  );
}
