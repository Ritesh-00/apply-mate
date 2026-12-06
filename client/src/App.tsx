import { useEffect, useState } from "react";
import { Loader2 } from "lucide-react";
import { ApiError } from "./api/client";
import { Navbar, type ActiveTab } from "./components/layout/Navbar";
import { Toast } from "./components/ui/Toast";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { AuthPanel } from "./features/auth/AuthPanel";
import { JobsWorkspace } from "./features/jobs/JobsWorkspace";
import { useJobs } from "./features/jobs/useJobs";
import { OutreachModal } from "./features/outreach/OutreachModal";
import { ResumePanel } from "./features/resume/ResumePanel";
import { ResumeUploadBanner } from "./features/resume/ResumeUploadBanner";
import { useResume } from "./features/resume/useResume";
import { TrackerView } from "./features/tracker/TrackerView";
import { useToast } from "./hooks/useToast";
import type { MatchedJob } from "./types/api";

function PortalWorkspace() {
  const { user, logout } = useAuth();
  const { toast, notify, dismiss } = useToast();
  const [activeTab, setActiveTab] = useState<ActiveTab>("jobs");
  const [loadingInitial, setLoadingInitial] = useState(true);
  const [outreachJob, setOutreachJob] = useState<MatchedJob | null>(null);

  const { resume, uploading, loadLatestResume, uploadResume } = useResume(notify);
  const {
    jobs,
    visibleJobs,
    selectedJob,
    setSelectedJobId,
    discovering,
    autoEmailing,
    updatingStatusId,
    keyword,
    setKeyword,
    quickFilter,
    setQuickFilter,
    filters,
    setFilters,
    autoOutreach,
    setAutoOutreach,
    loadJobs,
    discoverJobs,
    runAutoOutreach,
    updateJobStatus,
    markJobStatusLocal,
  } = useJobs(notify);

  useEffect(() => {
    let active = true;
    async function hydrate() {
      setLoadingInitial(true);
      try {
        await Promise.all([loadLatestResume(), loadJobs()]);
      } catch (err) {
        if (active) {
          notify("error", err instanceof ApiError ? err.message : "Failed to load workspace.");
        }
      } finally {
        if (active) setLoadingInitial(false);
      }
    }
    void hydrate();
    return () => {
      active = false;
    };
  }, [loadLatestResume, loadJobs, notify]);

  if (!user) return null;

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar
        user={user}
        activeTab={activeTab}
        onTabChange={setActiveTab}
        resume={resume}
        jobCount={visibleJobs.length}
        trackerCount={jobs.length}
        onLogout={logout}
      />

      <Toast toast={toast} onDismiss={dismiss} />

      <main className="mx-auto max-w-7xl px-4 py-5 sm:px-6">
        {loadingInitial ? (
          <div className="flex h-64 items-center justify-center gap-2 text-sm text-slate-500">
            <Loader2 className="h-4 w-4 animate-spin text-blue-600" />
            <span>Loading workspace...</span>
          </div>
        ) : (
          <>
            {!resume && activeTab === "jobs" && (
              <ResumeUploadBanner uploading={uploading} onUpload={uploadResume} />
            )}

            {activeTab === "jobs" && (
              <JobsWorkspace
                resume={resume}
                jobs={visibleJobs}
                allJobs={jobs}
                selectedJob={selectedJob}
                onSelectJob={setSelectedJobId}
                keyword={keyword}
                onKeywordChange={setKeyword}
                quickFilter={quickFilter}
                onQuickFilterChange={setQuickFilter}
                filters={filters}
                onFiltersChange={setFilters}
                autoOutreach={autoOutreach}
                onAutoOutreachChange={setAutoOutreach}
                onDiscover={() => void discoverJobs()}
                onAutoEmailNow={() => void runAutoOutreach()}
                discovering={discovering}
                autoEmailing={autoEmailing}
                updatingStatusId={updatingStatusId}
                onUpdateStatus={(id, status) => void updateJobStatus(id, status)}
                onOpenOutreach={setOutreachJob}
              />
            )}

            {activeTab === "tracker" && (
              <TrackerView
                jobs={jobs}
                onUpdateStatus={(id, status) => void updateJobStatus(id, status)}
                onOpenOutreach={setOutreachJob}
                onInspectJob={(id) => {
                  setSelectedJobId(id);
                  setActiveTab("jobs");
                }}
                updatingStatusId={updatingStatusId}
              />
            )}

            {activeTab === "resume" && (
              <ResumePanel
                resume={resume}
                uploading={uploading}
                onUpload={uploadResume}
                onSelectRole={(role) => {
                  setKeyword(role);
                  setActiveTab("jobs");
                }}
              />
            )}
          </>
        )}
      </main>

      {outreachJob && (
        <OutreachModal
          job={outreachJob}
          candidateName={user.full_name}
          resumeFilename={resume?.filename ?? null}
          onClose={() => setOutreachJob(null)}
          onSent={(jobId, message) => {
            markJobStatusLocal(jobId, "emailed");
            setOutreachJob(null);
            notify("success", message);
          }}
        />
      )}
    </div>
  );
}

function AppGate() {
  const { user, initializing } = useAuth();

  if (initializing) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 text-sm text-slate-500">
        <Loader2 className="mr-2 h-4 w-4 animate-spin text-blue-600" />
        <span>Loading ApplyMate...</span>
      </div>
    );
  }

  return user ? <PortalWorkspace /> : <AuthPanel />;
}

export default function App() {
  return (
    <AuthProvider>
      <AppGate />
    </AuthProvider>
  );
}
