"use client";
import { useEffect } from "react";
import { useRouter, usePathname } from "next/navigation";
import Link from "next/link";
import { useAuth } from "@/lib/auth";
import {
  Building2, LayoutDashboard, Users, Network, MapPin,
  Layers, MessageSquare, Calendar, DollarSign, FileText,
  FolderKanban, LogOut,
} from "lucide-react";

const NAV_SECTIONS = [
  {
    label: "Overview",
    items: [
      { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
    ],
  },
  {
    label: "Company",
    items: [
      { href: "/company", label: "Company Profile", icon: Building2 },
      { href: "/platforms", label: "Platforms", icon: Layers },
    ],
  },
  {
    label: "People",
    items: [
      { href: "/employees", label: "Employees", icon: Users },
      { href: "/departments", label: "Departments", icon: Network },
      { href: "/org-chart", label: "Org Chart", icon: Network },
      { href: "/offices", label: "Offices", icon: MapPin },
    ],
  },
  {
    label: "Operations",
    items: [
      { href: "/messages", label: "Messages", icon: MessageSquare },
      { href: "/meetings", label: "Meetings", icon: Calendar },
      { href: "/projects", label: "Projects", icon: FolderKanban },
    ],
  },
  {
    label: "Business",
    items: [
      { href: "/finance", label: "Finance", icon: DollarSign },
      { href: "/contracts", label: "Contracts", icon: FileText },
    ],
  },
];

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const { user, loading, hydrate, logout } = useAuth();
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => { hydrate(); }, [hydrate]);

  useEffect(() => {
    if (!loading && !user) router.push("/login");
  }, [loading, user, router]);

  if (loading || !user) {
    return <div className="min-h-screen flex items-center justify-center text-slate-500">Loading...</div>;
  }

  return (
    <div className="flex min-h-screen">
      <aside className="w-64 bg-slate-900 text-white flex flex-col">
        <div className="p-6 border-b border-slate-800">
          <div className="flex items-center gap-2">
            <div className="w-9 h-9 rounded-lg bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center font-bold">N</div>
            <div>
              <div className="font-semibold text-sm">Nexora HQ</div>
              <div className="text-xs text-slate-400">Headquarters</div>
            </div>
          </div>
        </div>
        <nav className="flex-1 p-3 space-y-4 overflow-y-auto">
          {NAV_SECTIONS.map((section) => (
            <div key={section.label}>
              <div className="px-3 mb-1 text-xs font-semibold text-slate-500 uppercase tracking-wider">
                {section.label}
              </div>
              <div className="space-y-0.5">
                {section.items.map(({ href, label, icon: Icon }) => {
                  const active = pathname === href || pathname.startsWith(href + "/");
                  return (
                    <Link
                      key={href}
                      href={href}
                      className={`flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition ${
                        active ? "bg-blue-600 text-white" : "text-slate-300 hover:bg-slate-800"
                      }`}
                    >
                      <Icon size={16} />
                      {label}
                    </Link>
                  );
                })}
              </div>
            </div>
          ))}
        </nav>
        <div className="p-4 border-t border-slate-800">
          <div className="text-sm text-slate-300 mb-1">{user.full_name}</div>
          <div className="text-xs text-slate-500 mb-3 capitalize">{user.role.replace("_", " ")}</div>
          <button
            onClick={logout}
            className="flex items-center gap-2 text-sm text-slate-400 hover:text-white transition"
          >
            <LogOut size={16} /> Sign out
          </button>
        </div>
      </aside>
      <main className="flex-1 p-8 overflow-auto">{children}</main>
    </div>
  );
}
