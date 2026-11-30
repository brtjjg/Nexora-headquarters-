"use client";
import { useQuery } from "@tanstack/react-query";
import api from "@/lib/api";
import Link from "next/link";
import { Users, Clock, Network, MapPin, Layers, Activity } from "lucide-react";
import { Card, CardBody, CardHeader, CardTitle } from "@/components/ui/Card";

export default function DashboardPage() {
  const { data, isLoading } = useQuery({
    queryKey: ["executive-dashboard"],
    queryFn: () => api.get("/dashboard/executive").then((r) => r.data),
    refetchInterval: 30000,
  });

  if (isLoading) return <div className="text-slate-500">Loading dashboard...</div>;
  if (!data) return <div className="text-slate-500">No data</div>;

  const { company, stats, department_breakdown, office_breakdown, recent_activity } = data;

  return (
    <div className="max-w-7xl">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-slate-900">Executive Dashboard</h1>
        <p className="text-slate-500 mt-1">
          {company.name}
          {company.city && ` · ${company.city}, ${company.country}`}
        </p>
      </div>

      {/* Top stat cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4 mb-8">
        <StatCard label="Active Employees" value={stats.total_employees} icon={Users} href="/employees" />
        <StatCard label="Pending Approvals" value={stats.pending_approvals} icon={Clock} href="/employees?status=pending_approval" highlight={stats.pending_approvals > 0} />
        <StatCard label="Departments" value={stats.total_departments} icon={Network} href="/departments" />
        <StatCard label="Offices" value={stats.total_offices} icon={MapPin} href="/offices" />
        <StatCard label="Platforms" value={stats.total_platforms} icon={Layers} href="/platforms" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        {/* Department breakdown */}
        <Card>
          <CardHeader><CardTitle>Headcount by Department</CardTitle></CardHeader>
          <CardBody>
            {department_breakdown.length > 0 ? (
              <div className="space-y-3">
                {department_breakdown.map((d: any) => {
                  const max = Math.max(...department_breakdown.map((x: any) => x.count), 1);
                  return (
                    <div key={d.id}>
                      <div className="flex items-center justify-between text-sm mb-1">
                        <span className="text-slate-700">{d.name}</span>
                        <span className="font-medium text-slate-900">{d.count}</span>
                      </div>
                      <div className="h-2 bg-slate-100 rounded-full overflow-hidden">
                        <div
                          className="h-full bg-blue-500 rounded-full transition-all"
                          style={{ width: `${(d.count / max) * 100}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>
            ) : (
              <p className="text-slate-400 text-sm">No data yet</p>
            )}
          </CardBody>
        </Card>

        {/* Office breakdown */}
        <Card>
          <CardHeader><CardTitle>Headcount by Office</CardTitle></CardHeader>
          <CardBody>
            {office_breakdown.length > 0 ? (
              <div className="space-y-2">
                {office_breakdown.map((o: any) => (
                  <div key={o.id} className="flex items-center justify-between text-sm py-2 border-b border-slate-100 last:border-0">
                    <div>
                      <div className="font-medium text-slate-900">{o.name}</div>
                      <div className="text-xs text-slate-500">{o.country}</div>
                    </div>
                    <span className="font-medium text-slate-900">{o.count}</span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-slate-400 text-sm">No data yet</p>
            )}
          </CardBody>
        </Card>
      </div>

      {/* Recent activity */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Activity size={16} /> Recent Activity
          </CardTitle>
        </CardHeader>
        <CardBody>
          {recent_activity.length > 0 ? (
            <div className="space-y-2">
              {recent_activity.map((a: any) => (
                <div key={a.id} className="flex items-center justify-between text-sm py-2 border-b border-slate-100 last:border-0">
                  <div className="flex items-center gap-3">
                    <div className="w-2 h-2 rounded-full bg-blue-500" />
                    <span className="text-slate-700">
                      <span className="capitalize font-medium">{a.action}</span>{" "}
                      <span className="text-slate-500">{a.entity_type.replace("_", " ")}</span>
                    </span>
                  </div>
                  <span className="text-xs text-slate-400">
                    {new Date(a.created_at).toLocaleString()}
                  </span>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-slate-400 text-sm">No activity yet</p>
          )}
        </CardBody>
      </Card>
    </div>
  );
}

function StatCard({
  label, value, icon: Icon, href, highlight,
}: {
  label: string; value: number; icon: any; href: string; highlight?: boolean;
}) {
  return (
    <Link href={href}>
      <Card className={`hover:shadow-md transition cursor-pointer ${highlight ? "border-amber-300 bg-amber-50" : ""}`}>
        <CardBody>
          <div className="flex items-center justify-between mb-2">
            <span className="text-slate-500 text-sm">{label}</span>
            <Icon size={18} className={highlight ? "text-amber-600" : "text-blue-600"} />
          </div>
          <div className="text-3xl font-bold text-slate-900">{value}</div>
        </CardBody>
      </Card>
    </Link>
  );
}
