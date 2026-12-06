import { Briefcase, FileText, Layers, LogOut } from "lucide-react";
import type { ResumeUploadResponse, UserPublic } from "../../types/api";

export type ActiveTab = "jobs" | "tracker" | "resume";

interface NavbarProps {
  user: UserPublic;
  activeTab: ActiveTab;
  onTabChange: (tab: ActiveTab) => void;
  resume: ResumeUploadResponse | null;
  jobCount: number;
  trackerCount: number;
  onLogout: () => void;
}

export function Navbar({
  user,
  activeTab,
  onTabChange,
  resume,
  jobCount,
  trackerCount,
  onLogout,
}: NavbarProps) {
  const navItems: { id: ActiveTab; label: string; count?: number; icon: typeof Briefcase }[] = [
    { id: "jobs", label: "Find Jobs", count: jobCount, icon: Briefcase },
    { id: "tracker", label: "Applications", count: trackerCount, icon: Layers },
    { id: "resume", label: "Resume & Insights", icon: FileText },
  ];

  return (
    <header className="sticky top-0 z-30 border-b border-slate-200 bg-white">
      <div className="mx-auto flex h-14 max-w-7xl items-center justify-between px-4 sm:px-6">
        <div className="flex items-center gap-8">
          <button
            type="button"
            onClick={() => onTabChange("jobs")}
            className="flex items-center gap-2 text-base font-semibold tracking-tight text-slate-900"
          >
            <span className="flex h-7 w-7 items-center justify-center rounded-md bg-blue-600 text-xs font-semibold text-white">
              AM
            </span>
            <span>ApplyMate</span>
          </button>

          <nav className="hidden items-center gap-1 sm:flex" aria-label="Primary navigation">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => onTabChange(item.id)}
                  className={`flex items-center gap-2 rounded-md px-3 py-1.5 text-sm font-medium transition-colors ${
                    isActive
                      ? "bg-slate-100 text-slate-900"
                      : "text-slate-600 hover:bg-slate-50 hover:text-slate-900"
                  }`}
                >
                  <Icon className="h-4 w-4 text-slate-500" />
                  <span>{item.label}</span>
                  {typeof item.count === "number" && item.count > 0 && (
                    <span className="rounded bg-slate-200/70 px-1.5 py-0.5 text-xs font-medium tabular-nums text-slate-700">
                      {item.count}
                    </span>
                  )}
                </button>
              );
            })}
          </nav>
        </div>

        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={() => onTabChange("resume")}
            className="hidden items-center gap-1.5 rounded-md border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-slate-100 md:inline-flex"
          >
            <FileText className="h-3.5 w-3.5 text-slate-500" />
            <span className="max-w-[160px] truncate">
              {resume ? resume.filename : "No resume uploaded"}
            </span>
          </button>

          <div className="hidden text-right sm:block">
            <p className="text-xs font-medium text-slate-900">{user.full_name}</p>
            <p className="text-xs text-slate-500">{user.email}</p>
          </div>

          <button
            type="button"
            onClick={onLogout}
            title="Sign out"
            className="inline-flex items-center gap-1.5 rounded-md border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
          >
            <LogOut className="h-3.5 w-3.5 text-slate-500" />
            <span className="hidden sm:inline">Sign out</span>
          </button>
        </div>
      </div>

      <div className="flex border-t border-slate-100 px-2 py-1 sm:hidden">
        {navItems.map((item) => {
          const isActive = activeTab === item.id;
          return (
            <button
              key={item.id}
              type="button"
              onClick={() => onTabChange(item.id)}
              className={`flex-1 rounded px-2 py-1.5 text-xs font-medium ${
                isActive ? "bg-slate-100 text-slate-900" : "text-slate-600"
              }`}
            >
              {item.label}
            </button>
          );
        })}
      </div>
    </header>
  );
}
