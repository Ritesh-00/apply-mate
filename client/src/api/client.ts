import type {
  EmailDraft,
  JobSearchFilters,
  JobStatus,
  MatchedJob,
  OutreachSendResponse,
  ResumeUploadResponse,
  TokenResponse,
  UserPublic,
} from "../types/api";

const API_BASE = (import.meta.env.VITE_API_BASE_URL as string | undefined)?.replace(/\/$/, "") || "";
const TOKEN_STORAGE_KEY = "applymate_token";

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_STORAGE_KEY);
}

export function setStoredToken(token: string | null): void {
  if (token) {
    localStorage.setItem(TOKEN_STORAGE_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_STORAGE_KEY);
  }
}

let unauthorizedHandler: (() => void) | null = null;
export function registerUnauthorizedHandler(handler: () => void): void {
  unauthorizedHandler = handler;
}

async function apiRequest<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers);

  if (token && !headers.has("Authorization")) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  if (!(options.body instanceof FormData) && options.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(`${API_BASE}/api/v1${path}`, {
    ...options,
    headers,
  });

  if (response.status === 401 && unauthorizedHandler && !path.startsWith("/auth/login")) {
    unauthorizedHandler();
  }

  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try {
      const body = await response.json();
      if (typeof body?.error === "string") {
        message = body.error;
      } else if (typeof body?.detail === "string") {
        message = body.detail;
      } else if (Array.isArray(body?.detail) && body.detail[0]?.msg) {
        message = body.detail[0].msg;
      }
    } catch {
      // Keep default status message
    }
    throw new ApiError(message, response.status);
  }

  return (await response.json()) as T;
}

export const authApi = {
  register(payload: { email: string; password: string; full_name: string }): Promise<UserPublic> {
    return apiRequest<UserPublic>("/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  login(payload: { email: string; password: string }): Promise<TokenResponse> {
    return apiRequest<TokenResponse>("/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  me(): Promise<UserPublic> {
    return apiRequest<UserPublic>("/auth/me");
  },
};

export const resumeApi = {
  upload(file: File): Promise<ResumeUploadResponse> {
    const formData = new FormData();
    formData.append("file", file);
    return apiRequest<ResumeUploadResponse>("/resumes/upload", {
      method: "POST",
      body: formData,
    });
  },
  latest(): Promise<ResumeUploadResponse> {
    return apiRequest<ResumeUploadResponse>("/resumes/latest");
  },
};

export interface DiscoverOptions {
  maxResultsPerRole?: number;
  autoSendEmails?: boolean;
  autoSendDryRun?: boolean;
  minMatchScore?: number;
  maxAutoEmails?: number;
}

export const jobsApi = {
  discover(filters: JobSearchFilters, options: DiscoverOptions = {}): Promise<MatchedJob[]> {
    const params = new URLSearchParams({
      max_results_per_role: String(options.maxResultsPerRole ?? 5),
      auto_send_emails: String(options.autoSendEmails ?? false),
      auto_send_dry_run: String(options.autoSendDryRun ?? false),
      min_match_score: String(options.minMatchScore ?? 55),
      max_auto_emails: String(options.maxAutoEmails ?? 5),
    });
    return apiRequest<MatchedJob[]>(`/jobs/discover?${params.toString()}`, {
      method: "POST",
      body: JSON.stringify(filters),
    });
  },
  list(status?: JobStatus): Promise<MatchedJob[]> {
    const query = status ? `?status=${encodeURIComponent(status)}` : "";
    return apiRequest<MatchedJob[]>(`/jobs${query}`);
  },
  updateStatus(jobId: string, status: JobStatus): Promise<{ status: string; job_id: string; new_status: JobStatus }> {
    return apiRequest(`/jobs/${encodeURIComponent(jobId)}/status`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    });
  },
};

export const outreachApi = {
  draft(jobId: string, candidateName: string): Promise<EmailDraft> {
    return apiRequest<EmailDraft>("/outreach/draft", {
      method: "POST",
      body: JSON.stringify({ job_id: jobId, candidate_name: candidateName }),
    });
  },
  send(draft: EmailDraft, dryRun: boolean, attachResume = true): Promise<OutreachSendResponse> {
    return apiRequest<OutreachSendResponse>("/outreach/send", {
      method: "POST",
      body: JSON.stringify({ draft, dry_run: dryRun, attach_resume: attachResume }),
    });
  },
  autoSend(payload: {
    min_match_score: number;
    max_emails: number;
    dry_run: boolean;
    attach_resume?: boolean;
  }): Promise<MatchedJob[]> {
    return apiRequest<MatchedJob[]>("/outreach/auto-send", {
      method: "POST",
      body: JSON.stringify({ attach_resume: true, ...payload }),
    });
  },
};
