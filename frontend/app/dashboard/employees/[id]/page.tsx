"use client";
import { useParams, useRouter } from "next/navigation";
import { useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import api from "@/lib/api";
import { Avatar } from "@/components/employees/Avatar";
import { Badge } from "@/components/ui/Badge";
import { toast } from "sonner";
import { Check, X, Mail, Phone, Building2, MapPin, Calendar, Briefcase } from "lucide-react";

export default function EmployeeProfilePage() {
  const { id } = useParams() as { id: string };
  const router = useRouter();
  const qc = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["employee", id],
    queryFn: () => api.get(`/employees/${id}`).then((r) => r.data.employee),
  });

  const [rejectReason, setRejectReason] = useState("");
  const [showReject, setShowReject] = useState(false);

  const approve = async () => {
    try {
      await api.post(`/employees/${id}/approve`);
      toast.success("Employee approved and account created");
      qc.invalidateQueries({ queryKey: ["employee", id] });
    } catch (err: any) {
      toast.error(err.response?.data?.message ?? "Approval failed");
    }
  };

  const reject = async () => {
    try {
      await api.post(`/employees/${id}/reject`, { reason: rejectReason });
      toast.success("Employee rejected");
      router.push("/employees");
    } catch (err: any) {
      toast.error(err.response?.data?.message ?? "Rejection failed");
    }
  };

  if (isLoading) return <div className="text-slate-500">Loading...</div>;
  if (!data) return <div className="text-slate-500">Employee not found</div>;

  return (
    <div className="max-w-4xl">
      <div className="bg-white rounded-xl border border-slate-200 p-6 mb-6">
        <div className="flex items-start gap-6">
          <Avatar name={data.full_name} url={data.profile_photo_url} size={80} />
          <div className="flex-1">
            <div className="flex items-center gap-3 mb-1">
              <h1 className="text-2xl font-bold text-slate-900">{data.full_name}</h1>
              <Badge variant={data.employment_status}>
                {data.employment_status.replace("_", " ")}
              </Badge>
            </div>
            <p className="text-slate-600">{data.job_title}</p>
            <p className="text-sm text-slate-400 mt-1">{data.employee_number}</p>
          </div>
        </div>

        {data.employment_status === "pending_approval" && (
          <div className="mt-6 p-4 bg-amber-50 border border-amber-200 rounded-lg">
            <p className="text-sm text-amber-800 mb-3 font-medium">
              This employee is awaiting approval. Approving will create their user account.
            </p>
            <div className="flex gap-2">
              <button
                onClick={approve}
                className="flex items-center gap-1.5 px-3 py-1.5 bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-medium rounded-lg"
              >
                <Check size={14} /> Approve
              </button>
              <button
                onClick={() => setShowReject(!showReject)}
                className="flex items-center gap-1.5 px-3 py-1.5 bg-white hover:bg-slate-50 border border-slate-300 text-slate-700 text-sm font-medium rounded-lg"
              >
                <X size={14} /> Reject
              </button>
            </div>
            {showReject && (
              <div className="mt-3 flex gap-2">
                <input
                  placeholder="Rejection reason"
                  value={rejectReason}
                  onChange={(e) => setRejectReason(e.target.value)}
                  className="flex-1 px-3 py-2 border border-slate-300 rounded-lg text-sm"
                />
                <button
                  onClick={reject}
                  className="px-3 py-2 bg-red-600 hover:bg-red-700 text-white text-sm rounded-lg"
                >
                  Confirm Reject
                </button>
              </div>
            )}
          </div>
        )}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h2 className="font-semibold text-slate-900 mb-4">Contact</h2>
          <div className="space-y-3 text-sm">
            <div className="flex items-center gap-2 text-slate-700">
              <Mail size={16} className="text-slate-400" /> {data.email}
            </div>
            {data.phone && (
              <div className="flex items-center gap-2 text-slate-700">
                <Phone size={16} className="text-slate-400" /> {data.phone}
              </div>
            )}
            {data.department && (
              <div className="flex items-center gap-2 text-slate-700">
                <Building2 size={16} className="text-slate-400" /> {data.department.name}
              </div>
            )}
            {data.office && (
              <div className="flex items-center gap-2 text-slate-700">
                <MapPin size={16} className="text-slate-400" /> {data.office.name}, {data.office.country}
              </div>
            )}
          </div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h2 className="font-semibold text-slate-900 mb-4">Employment</h2>
          <div className="space-y-3 text-sm">
            <div className="flex justify-between">
              <span className="text-slate-500">Type</span>
              <span className="font-medium capitalize">{data.employment_type.replace("_", " ")}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Hire Date</span>
              <span className="font-medium">
                {data.hire_date ? new Date(data.hire_date).toLocaleDateString() : "—"}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Manager</span>
              <span className="font-medium">{data.reporting_manager?.full_name ?? "—"}</span>
            </div>
            {data.salary_amount && (
              <div className="flex justify-between">
                <span className="text-slate-500">Salary</span>
                <span className="font-medium">
                  {data.salary_currency} {data.salary_amount.toLocaleString()}
                </span>
              </div>
            )}
          </div>
        </div>

        {data.bio && (
          <div className="bg-white rounded-xl border border-slate-200 p-6 md:col-span-2">
            <h2 className="font-semibold text-slate-900 mb-3">Bio</h2>
            <p className="text-slate-700 leading-relaxed">{data.bio}</p>
          </div>
        )}
      </div>
    </div>
  );
}
