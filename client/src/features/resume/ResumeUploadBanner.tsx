import { useRef } from "react";
import { Loader2, Upload } from "lucide-react";

interface ResumeUploadBannerProps {
  uploading: boolean;
  onUpload: (file: File) => Promise<void>;
}

export function ResumeUploadBanner({ uploading, onUpload }: ResumeUploadBannerProps) {
  const fileRef = useRef<HTMLInputElement | null>(null);

  return (
    <div className="mb-4 flex flex-wrap items-center justify-between gap-4 rounded-lg border border-blue-200 bg-blue-50/60 px-4 py-3">
      <div>
        <p className="text-sm font-medium text-slate-900">
          Upload your PDF resume to unlock role extraction and job matching
        </p>
        <p className="text-xs text-slate-600">
          ApplyMate extracts your top 5 roles, stores embeddings, and scores every position against your profile.
        </p>
      </div>
      <div>
        <input
          ref={fileRef}
          type="file"
          accept=".pdf,application/pdf"
          className="hidden"
          onChange={(e) => {
            const file = e.target.files?.[0];
            if (file) void onUpload(file);
          }}
        />
        <button
          type="button"
          disabled={uploading}
          onClick={() => fileRef.current?.click()}
          className="inline-flex items-center gap-2 rounded-md bg-blue-600 px-3.5 py-2 text-xs font-medium text-white hover:bg-blue-700 disabled:opacity-60"
        >
          {uploading ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Upload className="h-3.5 w-3.5" />}
          <span>{uploading ? "Analyzing PDF..." : "Upload Resume PDF"}</span>
        </button>
      </div>
    </div>
  );
}
