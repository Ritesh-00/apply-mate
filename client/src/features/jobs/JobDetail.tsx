import {
  Bookmark,
  Building2,
  Check,
  ExternalLink,
  Globe,
  Mail,
  MapPin,
  XCircle,
} from "lucide-react";
import { Badge, MatchScoreBadge, StatusBadge } from "../../components/ui/Badge";
import { EmptyState } from "../../components/ui/EmptyState";
import type { JobStatus, MatchedJob } from "../../types/api";

interface JobDetailProps {
  job: MatchedJob | null;
  onUpdateStatus: (jobId: string, status: JobStatus) => void;
  onOpenOutreach: (job: MatchedJob) => void;
  updatingStatusId: string | null;
}

export function JobDetail({
  job,
  onUpdateStatus,
  onOpenOutreach,
  updatingStatusId,
}: JobDetailProps) {
  if (!job) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white">
        <EmptyState
          minHeightClass="min-h-[420px]"
          title="Select a job posting"
          description="Choose a role from the list on the left to view match insights, apply links, and hiring contact outreach."
        />
      </div>
    );
  }

  const isUpdating = updatingStatusId === job.job_id;

  return (
    <div className="rounded-lg border border-slate-200 bg-white">
      <div className="border-b border-slate-200 p-5">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="text-xl font-semibold tracking-tight text-slate-900">{job.job_title}</h2>
              <StatusBadge status={job.status} />
            </div>

            <div className="mt-1.5 flex flex-wrap items-center gap-x-4 gap-y-1 text-sm text-slate-600">
              <span className="inline-flex items-center gap-1.5 font-medium text-slate-800">
                <Building2 className="h-4 w-4 text-slate-400" />
                {job.company_name}
              </span>
              <span className="inline-flex items-center gap-1.5">
                <MapPin className="h-4 w-4 text-slate-400" />
                {job.location}
              </span>
              <span className="inline-flex items-center gap-1.5">
                <Globe className="h-4 w-4 text-slate-400" />
                {job.source_platform}
              </span>
            </div>
          </div>

          <MatchScoreBadge score={job.match_score} />
        </div>

        <div className="mt-3 flex flex-wrap items-center gap-2 text-xs text-slate-600">
          {job.work_mode !== "unknown" && (
            <Badge className="bg-slate-50 px-2.5 py-1 capitalize text-slate-600">{job.work_mode}</Badge>
          )}
          {job.employment_type !== "unknown" && (
            <Badge className="bg-slate-50 px-2.5 py-1 capitalize text-slate-600">
              {job.employment_type}
            </Badge>
          )}
          {job.salary_range && (
            <Badge className="bg-slate-50 px-2.5 py-1 text-slate-700">{job.salary_range}</Badge>
          )}
          {job.hr_email && (
            <Badge className="gap-1.5 bg-slate-50 px-2.5 py-1 text-slate-700">
              <Mail className="h-3.5 w-3.5 text-blue-600" />
              {job.hr_email}
            </Badge>
          )}
        </div>

        <div className="mt-4 flex flex-wrap items-center gap-2">
          <a
            href={job.apply_link}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 rounded-md bg-blue-600 px-3.5 py-2 text-sm font-medium text-white transition-colors hover:bg-blue-700"
          >
            <span>Apply on Portal</span>
            <ExternalLink className="h-4 w-4" />
          </a>

          <button
            type="button"
            disabled={!job.hr_email}
            onClick={() => onOpenOutreach(job)}
            title={job.hr_email ? `Draft email to ${job.hr_email}` : "No hiring team email found on this posting"}
            className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3.5 py-2 text-sm font-medium text-slate-800 transition-colors hover:bg-slate-50 disabled:cursor-not-allowed disabled:bg-slate-100 disabled:text-slate-400"
          >
            <Mail className="h-4 w-4 text-blue-600" />
            <span>{job.status === "emailed" ? "Draft Follow-up" : "Draft HR Email"}</span>
          </button>

          <button
            type="button"
            disabled={isUpdating}
            onClick={() => onUpdateStatus(job.job_id, job.status === "saved" ? "new" : "saved")}
            className={`inline-flex items-center gap-1.5 rounded-md border px-3 py-2 text-sm font-medium transition-colors ${
              job.status === "saved"
                ? "border-blue-200 bg-blue-50 text-blue-700"
                : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
            }`}
          >
            <Bookmark className="h-4 w-4" />
            <span>{job.status === "saved" ? "Saved" : "Save"}</span>
          </button>

          <button
            type="button"
            disabled={isUpdating}
            onClick={() => onUpdateStatus(job.job_id, "applied")}
            className={`inline-flex items-center gap-1.5 rounded-md border px-3 py-2 text-sm font-medium transition-colors ${
              job.status === "applied"
                ? "border-emerald-200 bg-emerald-50 text-emerald-700"
                : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
            }`}
          >
            <Check className="h-4 w-4" />
            <span>{job.status === "applied" ? "Applied" : "Mark Applied"}</span>
          </button>

          <button
            type="button"
            disabled={isUpdating}
            onClick={() => onUpdateStatus(job.job_id, "dismissed")}
            className="inline-flex items-center gap-1.5 rounded-md border border-slate-200 bg-white px-3 py-2 text-sm font-medium text-slate-600 transition-colors hover:bg-slate-50"
          >
            <XCircle className="h-4 w-4" />
            <span>Dismiss</span>
          </button>
        </div>
      </div>

      <div className="space-y-6 p-5">
        {(job.matched_skills.length > 0 || job.missing_skills.length > 0) && (
          <div className="grid grid-cols-1 gap-4 rounded-md border border-slate-200 bg-slate-50/70 p-4 sm:grid-cols-2">
            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                Matched Resume Skills
              </h3>
              <div className="mt-2 flex flex-wrap gap-1.5">
                {job.matched_skills.length > 0 ? (
                  job.matched_skills.map((skill) => (
                    <Badge key={skill} tone="emerald">
                      {skill}
                    </Badge>
                  ))
                ) : (
                  <span className="text-xs text-slate-500">No direct keyword overlap detected</span>
                )}
              </div>
            </div>

            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                Resume Skills Not Mentioned
              </h3>
              <div className="mt-2 flex flex-wrap gap-1.5">
                {job.missing_skills.length > 0 ? (
                  job.missing_skills.map((skill) => (
                    <Badge key={skill} className="bg-white text-slate-600">
                      {skill}
                    </Badge>
                  ))
                ) : (
                  <span className="text-xs text-slate-500">All listed skills align</span>
                )}
              </div>
            </div>
          </div>
        )}

        <div>
          <h3 className="text-[15px] font-semibold text-slate-900">Role Description</h3>
          <p className="mt-2 whitespace-pre-line text-sm leading-relaxed text-slate-700">
            {job.description}
          </p>
        </div>
      </div>
    </div>
  );
}
