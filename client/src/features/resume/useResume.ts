import { useCallback, useState } from "react";
import { ApiError, resumeApi } from "../../api/client";
import type { ResumeUploadResponse } from "../../types/api";

export function useResume(onNotify: (type: "success" | "error", message: string) => void) {
  const [resume, setResume] = useState<ResumeUploadResponse | null>(null);
  const [uploading, setUploading] = useState(false);

  const loadLatestResume = useCallback(async () => {
    try {
      const latest = await resumeApi.latest();
      setResume(latest);
    } catch (err) {
      if (err instanceof ApiError && err.status === 404) {
        setResume(null);
        return;
      }
      throw err;
    }
  }, []);

  const uploadResume = useCallback(
    async (file: File) => {
      setUploading(true);
      try {
        const uploaded = await resumeApi.upload(file);
        setResume(uploaded);
        onNotify(
          "success",
          `Resume '${uploaded.filename}' analyzed (${uploaded.analysis.top_5_roles.length} target roles extracted).`,
        );
      } catch (err) {
        onNotify("error", err instanceof ApiError ? err.message : "Failed to analyze resume.");
        throw err;
      } finally {
        setUploading(false);
      }
    },
    [onNotify],
  );

  return { resume, uploading, loadLatestResume, uploadResume };
}
