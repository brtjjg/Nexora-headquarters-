"use client";
import { useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import api from "@/lib/api";
import { toast } from "sonner";
import { Plus, ChevronRight, ChevronDown, Users } from "lucide-react";
import { Department } from "@/lib/types";

export default function DepartmentsPage() {
  const qc = useQueryClient();
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ name: "", code: "", description: "", parent_department_id: "" });

  const { data } = useQuery({
    queryKey: ["departments-tree"],
    queryFn: () => api.get("/departments").then((r) => r.data.departments),
  });

  const { data: flat } = useQuery({
    queryKey: ["departments-flat"],
    queryFn: () => api.get("/departments?flat=true").then((r) => r.data.departments),
  });

  const create = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/departments", {
        ...form,
        parent_department_id: form.parent_department_id || null,
      });
      toast.success("Department created");
      setShowForm(false);
      setForm({ name: "", code: "", description: "", parent_department_id: "" });
      qc.invalidateQueries({ queryKey: ["departments-tree"] });
      qc.invalidateQueries({ queryKey: ["departments-flat"] });
    } catch (err: any) {
      toast.error(err.response?.data?.message ?? "Create failed");
    }
  };

  return (
    <div className="max-w-4xl">
      <div className="flex items-start justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Departments</h1>
          <p className="text-slate-500 mt-1">Organizational structure</p>
        </div>
        <button
          onClick={() => setShowForm(!showForm)}
          className="flex items-center gap-1.5 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium rounded-lg"
        >
          <Plus size={16} /> New Department
        </button>
      </div>

      {showForm && (
        <form onSubmit={create} className="bg-white rounded-xl border border-slate-200 p-6 mb-6 space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <input
              placeholder="Department name *"
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              required
              className="px-3 py-2 border border-slate-300 rounded-lg text-sm"
            />
            <input
              placeholder="Code (e.g. HR)"
              value={form.code}
              onChange={(e) => setForm({ ...form, code: e.target.value })}
              className="px-3 py-2 border border-slate-300 rounded-lg text-sm"
            />
          </div>
          <textarea
            placeholder="Description"
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
            rows={2}
            className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
          />
          <select
            value={form.parent_department_id}
            onChange={(e) => setForm({ ...form, parent_department_id: e.target.value })}
            className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
          >
            <option value="">No parent (top-level department)</option>
            {flat?.map((d: any) => (
              <option key={d.id} value={d.id}>{d.name}</option>
            ))}
          </select>
          <button
            type="submit"
            className="px-4 py-2 bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-medium rounded-lg"
          >
            Create Department
          </button>
        </form>
      )}

      <div className="space-y-2">
        {data?.map((dept: Department) => (
          <DepartmentNode key={dept.id} dept={dept} level={0} />
        ))}
        {data?.length === 0 && (
          <div className="text-center py-12 text-slate-400">No departments yet</div>
        )}
      </div>
    </div>
  );
}

function DepartmentNode({ dept, level }: { dept: Department; level: number }) {
  const [expanded, setExpanded] = useState(level < 1);
  const hasChildren = dept.children && dept.children.length > 0;

  return (
    <div>
      <div
        className="bg-white rounded-lg border border-slate-200 p-4 flex items-center gap-3 hover:border-blue-300 transition"
        style={{ marginLeft: level * 24 }}
      >
        {hasChildren ? (
          <button onClick={() => setExpanded(!expanded)} className="text-slate-400 hover:text-slate-700">
            {expanded ? <ChevronDown size={16} /> : <ChevronRight size={16} />}
          </button>
        ) : (
          <div className="w-4" />
        )}
        <div className="flex-1">
          <div className="font-medium text-slate-900">{dept.name}</div>
          <div className="text-xs text-slate-500 mt-0.5">
            {dept.code && `${dept.code} · `}
            {dept.head ? `Head: ${dept.head.full_name}` : "No head assigned"}
          </div>
        </div>
        <div className="flex items-center gap-2 text-sm text-slate-500">
          <Users size={14} />
          {dept.employee_count}
        </div>
      </div>
      {expanded && hasChildren && (
        <div className="mt-2 space-y-2">
          {dept.children!.map((child) => (
            <DepartmentNode key={child.id} dept={child} level={level + 1} />
          ))}
        </div>
      )}
    </div>
  );
}
