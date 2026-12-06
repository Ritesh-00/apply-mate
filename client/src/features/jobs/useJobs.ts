import { useCallback, useMemo, useState } from "react";
import { ApiError, jobsApi } from "../../api/client";
import type { JobSearchFilters, JobStatus, MatchedJob } from "../../types/api";

export type QuickListFilter = "all" | "with_email" | "high_match";

export function useJobs(onNotify: (type: "success" | "error", message: string) => void) {
  const [jobs, setJobs] = useState<MatchedJob[]>([]);
  const [selectedJobId, setSelectedJobId] = useState<string | null>(null);
  const [discovering, setDiscovering] = useState(false);
  const [updatingStatusId, setUpdatingStatusId] = useState<string | null>(null);
  const [keyword, setKeyword] = useState("");
  const [quickFilter, setQuickFilter] = useState<QuickListFilter>("all");
  const [filters, setFilters] = useState<JobSearchFilters>({
    employment_type: "both",
    work_mode: "any",
    location: null,
    min_salary: null,
    max_salary: null,
  });

  const loadJobs = useCallback(async () => {
    const tracked = await jobsApi.list();
    setJobs(tracked);
    if (tracked.length > 0) {
      setSelectedJobId((prev) => prev ?? tracked[0].job_id);
    }
  }, []);

  const discoverJobs = useCallback(async () => {
    setDiscovering(true);
    try {
      const discovered = await jobsApi.discover(filters, 5);
      setJobs((prev) => {
        const byId = new Map<string, MatchedJob>();
        for (const item of discovered) byId.set(item.job_id, item);
        for (const existing of prev) {
          if (!byId.has(existing.job_id)) byId.set(existing.job_id, existing);
        }
        return Array.from(byId.values()).sort((a, b) => b.match_score - a.match_score);
      });

      if (discovered.length > 0) {
        setSelectedJobId(discovered[0].job_id);
        onNotify("success", `Found ${discovered.length} matching positions.`);
      } else {
        onNotify("error", "No new job postings matched your current filters.");
      }
    } catch (err) {
      onNotify("error", err instanceof ApiError ? err.message : "Job discovery failed.");
    } finally {
      setDiscovering(false);
    }
  }, [filters, onNotify]);

  const updateJobStatus = useCallback(
    async (jobId: string, nextStatus: JobStatus) => {
      setUpdatingStatusId(jobId);
      let snapshot: MatchedJob[] = [];
      setJobs((curr) => {
        snapshot = curr;
        return curr.map((j) => (j.job_id === jobId ? { ...j, status: nextStatus } : j));
      });
      try {
        await jobsApi.updateStatus(jobId, nextStatus);
        onNotify("success", `Marked job as ${nextStatus}.`);
      } catch (err) {
        setJobs(snapshot);
        onNotify("error", err instanceof ApiError ? err.message : "Could not update job status.");
      } finally {
        setUpdatingStatusId(null);
      }
    },
    [onNotify],
  );

  const markJobStatusLocal = useCallback((jobId: string, nextStatus: JobStatus) => {
    setJobs((curr) => curr.map((j) => (j.job_id === jobId ? { ...j, status: nextStatus } : j)));
  }, []);

  const visibleJobs = useMemo(() => {
    const q = keyword.trim().toLowerCase();
    return jobs.filter((job) => {
      if (job.status === "dismissed" && quickFilter === "all" && !q) return false;
      if (quickFilter === "with_email" && !job.hr_email) return false;
      if (quickFilter === "high_match" && job.match_score < 75) return false;
      if (!q) return true;
      return (
        job.job_title.toLowerCase().includes(q) ||
        job.company_name.toLowerCase().includes(q) ||
        job.location.toLowerCase().includes(q) ||
        job.description.toLowerCase().includes(q) ||
        job.matched_skills.some((s) => s.toLowerCase().includes(q))
      );
    });
  }, [jobs, keyword, quickFilter]);

  const selectedJob = useMemo(() => {
    if (!selectedJobId) return visibleJobs[0] ?? null;
    return jobs.find((j) => j.job_id === selectedJobId) ?? visibleJobs[0] ?? null;
  }, [jobs, visibleJobs, selectedJobId]);

  return {
    jobs,
    visibleJobs,
    selectedJob,
    selectedJobId,
    setSelectedJobId,
    discovering,
    updatingStatusId,
    keyword,
    setKeyword,
    quickFilter,
    setQuickFilter,
    filters,
    setFilters,
    loadJobs,
    discoverJobs,
    updateJobStatus,
    markJobStatusLocal,
  };
}
