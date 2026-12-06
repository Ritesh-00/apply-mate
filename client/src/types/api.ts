export type ExperienceLevel = "intern" | "junior" | "mid" | "senior";
export type EmploymentTypeFilter = "job" | "internship" | "both";
export type WorkModeFilter = "remote" | "hybrid" | "onsite" | "any";
export type JobWorkMode = "remote" | "hybrid" | "onsite" | "unknown";
export type JobEmploymentType = "job" | "internship" | "unknown";
export type JobStatus = "new" | "saved" | "applied" | "emailed" | "dismissed";

export interface UserPublic {
  id: string;
  email: string;
  full_name: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: UserPublic;
}

export interface ResumeAnalysis {
  top_5_roles: string[];
  skills: string[];
  experience_level: ExperienceLevel;
  summary: string;
  improvements: string[];
}

export interface ResumeUploadResponse {
  resume_id: string;
  user_id: string;
  filename: string;
  analysis: ResumeAnalysis;
}

export interface JobSearchFilters {
  employment_type: EmploymentTypeFilter;
  work_mode: WorkModeFilter;
  location: string | null;
  min_salary: number | null;
  max_salary: number | null;
}

export interface MatchedJob {
  job_id: string;
  job_title: string;
  company_name: string;
  location: string;
  work_mode: JobWorkMode;
  employment_type: JobEmploymentType;
  salary_range: string | null;
  description: string;
  apply_link: string;
  hr_email: string | null;
  source_platform: string;
  match_score: number;
  matched_skills: string[];
  missing_skills: string[];
  status: JobStatus;
}

export interface EmailDraft {
  job_id: string;
  recipient_email: string;
  subject: string;
  body: string;
}

export interface OutreachSendResponse {
  status: string;
  job_id: string;
  recipient: string;
  attachment?: string | null;
}
