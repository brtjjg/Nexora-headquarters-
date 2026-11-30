import { clsx } from "clsx";

const COLORS: Record<string, string> = {
  active: "bg-emerald-100 text-emerald-800",
  pending_approval: "bg-amber-100 text-amber-800",
  rejected: "bg-red-100 text-red-800",
  on_leave: "bg-blue-100 text-blue-800",
  suspended: "bg-orange-100 text-orange-800",
  terminated: "bg-slate-200 text-slate-700",
  development: "bg-amber-100 text-amber-800",
  planned: "bg-slate-100 text-slate-700",
  deprecated: "bg-red-100 text-red-700",
};

export function Badge({ children, variant }: { children: React.ReactNode; variant?: string }) {
  const color = variant ? COLORS[variant] ?? "bg-slate-100 text-slate-700" : "bg-slate-100 text-slate-700";
  return (
    <span className={clsx("inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium capitalize", color)}>
      {children}
    </span>
  );
}
