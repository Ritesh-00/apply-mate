import { useCallback, useEffect, useState } from "react";
import type { ToastMessage } from "../components/ui/Toast";

export function useToast(durationMs = 4500) {
  const [toast, setToast] = useState<ToastMessage | null>(null);

  const notify = useCallback((type: ToastMessage["type"], message: string) => {
    setToast({ type, message });
  }, []);

  const dismiss = useCallback(() => {
    setToast(null);
  }, []);

  useEffect(() => {
    if (!toast) return;
    const timer = window.setTimeout(() => setToast(null), durationMs);
    return () => window.clearTimeout(timer);
  }, [toast, durationMs]);

  return { toast, notify, dismiss };
}
