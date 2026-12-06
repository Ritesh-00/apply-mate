export function EmptyState({
  title,
  description,
  minHeightClass = "min-h-[260px]",
}: {
  title: string;
  description: string;
  minHeightClass?: string;
}) {
  return (
    <div className={`flex flex-col items-center justify-center px-6 text-center ${minHeightClass}`}>
      <p className="text-[15px] font-medium text-slate-900">{title}</p>
      <p className="mt-1 max-w-sm text-xs leading-relaxed text-slate-500">{description}</p>
    </div>
  );
}
