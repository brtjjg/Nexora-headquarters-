"use client";
import Link from "next/link";
import { Employee } from "@/lib/types";
import { Avatar } from "./Avatar";
import { Badge } from "@/components/ui/Badge";

export function EmployeeCard({ employee }: { employee: Employee }) {
  return (
    <Link
      href={`/employees/${employee.id}`}
      className="block bg-white rounded-xl border border-slate-200 p-4 hover:shadow-md hover:border-blue-300 transition"
    >
      <div className="flex items-start gap-3">
        <Avatar name={employee.full_name} url={employee.profile_photo_url} size={44} />
        <div className="flex-1 min-w-0">
          <div className="font-medium text-slate-900 truncate">{employee.full_name}</div>
          <div className="text-sm text-slate-500 truncate">{employee.job_title}</div>
          <div className="text-xs text-slate-400 mt-1">
            {employee.employee_number}
            {employee.department && ` · ${employee.department.name}`}
          </div>
        </div>
        <Badge variant={employee.employment_status}>
          {employee.employment_status.replace("_", " ")}
        </Badge>
      </div>
    </Link>
  );
}
