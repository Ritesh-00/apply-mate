import { X } from "lucide-react";

export interface ToastMessage {
  type: "success" | "error";
  message: string;
}

export function Toast({ toast, onDismiss }: { toast: ToastMessage | null; onDismiss: () => void }) {
  if (!toast) return null;

  return (
    <div
      role="status"
      aria-live="polite"
      className="fixed right-4 bottom-4 z-50 flex max-w-sm items-center gap-3 rounded-md border border-slate-200 bg-white px-4 py-3 shadow-md"
    >
      <span
        className={`h-2 w-2 shrink-0 rounded-full ${
          toast.type === "success" ? "bg-emerald-600" : "bg-red-600"
        }`}
      />
      <p className="text-xs font-medium text-slate-800">{toast.message}</p>
      <button
        type="button"
        onClick={onDismiss}
        aria-label="Dismiss notification"
        className="text-slate-400 hover:text-slate-700"
      >
        <X className="h-3.5 w-3.5" />
      </button>
    </div>
  );
}
