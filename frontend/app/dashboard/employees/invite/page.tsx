"use client";
import { useQuery } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import { useRouter } from "next/navigation";
import api from "@/lib/api";
import { toast } from "sonner";
import Link from "next/link";

export default function InviteEmployeePage() {
  const router = useRouter();
  const { register, handleSubmit, reset, formState: { isSubmitting } } = useForm();

  const { data: depts } = useQuery({
    queryKey: ["departments-flat"],
    queryFn: () => api.get("/departments?flat=true").then((r) => r.data.departments),
  });

  const { data: offices } = useQuery({
    queryKey: ["offices"],
    queryFn: () => api.get("/offices").then((r) => r.data.offices),
  });

  const { data: managers } = useQuery({
    queryKey: ["employees-active"],
    queryFn: () => api.get("/employees?status=active").then((r) => r.data.employees),
  });

  const onSubmit = async (values: any) => {
    try {
      await api.post("/employees/invite", values);
      toast.success("Invitation created — pending approval");
      router.push("/employees?status=pending_approval");
    } catch (err: any) {
      toast.error(err.response?.data?.message ?? "Invitation failed");
    }
  };

  return (
    <div className="max-w-2xl">
      <div className="mb-6">
        <Link href="/employees" className="text-sm text-blue-600 hover:underline">← Back to employees</Link>
        <h1 className="text-2xl font-bold text-slate-900 mt-2">Invite Employee</h1>
        <p className="text-slate-500 mt-1">
          The invitation will be submitted for approval before the employee is activated.
        </p>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="bg-white rounded-xl border border-slate-200 p-6 space-y-5">
        <div className="grid grid-cols-2 gap-4">
          <Field label="First Name" {...register("first_name", { required: true })} />
          <Field label="Last Name" {...register("last_name", { required: true })} />
        </div>

        <Field label="Work Email" type="email" {...register("email", { required: true })} />
        <Field label="Phone (optional)" {...register("phone")} />
        <Field label="Job Title" {...register("job_title", { required: true })} />

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Employment Type</label>
          <select {...register("employment_type")} className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm">
            <option value="full_time">Full Time</option>
            <option value="part_time">Part Time</option>
            <option value="contract">Contract</option>
            <option value="intern">Intern</option>
            <option value="consultant">Consultant</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Department</label>
          <select {...register("department_id")} className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm">
            <option value="">— Select —</option>
            {depts?.map((d: any) => (
              <option key={d.id} value={d.id}>{d.name}</option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Office</label>
          <select {...register("office_id")} className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm">
            <option value="">— Select —</option>
            {offices?.map((o: any) => (
              <option key={o.id} value={o.id}>{o.name} ({o.country})</option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Reporting Manager</label>
          <select {...register("reporting_manager_id")} className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm">
            <option value="">— None —</option>
            {managers?.map((m: any) => (
              <option key={m.id} value={m.id}>
                {m.first_name} {m.last_name} — {m.job_title}
              </option>
            ))}
          </select>
        </div>

        <Field label="Hire Date" type="date" {...register("hire_date")} />

        <div className="pt-2 flex gap-2">
          <button
            type="submit"
            disabled={isSubmitting}
            className="px-5 py-2.5 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white text-sm font-medium rounded-lg"
          >
            {isSubmitting ? "Creating..." : "Create Invitation"}
          </button>
          <Link
            href="/employees"
            className="px-5 py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-700 text-sm font-medium rounded-lg"
          >
            Cancel
          </Link>
        </div>
      </form>
    </div>
  );
}

function Field({ label, ...props }: { label: string } & React.InputHTMLAttributes<HTMLInputElement>) {
  return (
    <div>
      <label className="block text-sm font-medium text-slate-700 mb-1">{label}</label>
      <input {...props} className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 outline-none" />
    </div>
  );
}
