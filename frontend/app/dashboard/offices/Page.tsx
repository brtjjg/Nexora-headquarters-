"use client";
import { useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import api from "@/lib/api";
import { toast } from "sonner";
import { Plus, MapPin, Users } from "lucide-react";

export default function OfficesPage() {
  const qc = useQueryClient();
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({
    name: "", office_type: "branch", country: "", city: "", address: "", timezone: "Africa/Nairobi",
  });

  const { data } = useQuery({
    queryKey: ["offices"],
    queryFn: () => api.get("/offices").then((r) => r.data.offices),
  });

  const create = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/offices", form);
      toast.success("Office created");
      setShowForm(false);
      setForm({ name: "", office_type: "branch", country: "", city: "", address: "", timezone: "Africa/Nairobi" });
      qc.invalidateQueries({ queryKey: ["offices"] });
    } catch (err: any) {
      toast.error(err.response?.data?.message ?? "Create failed");
    }
  };

  return (
    <div className="max-w-4xl">
      <div className="flex items-start justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Offices</h1>
          <p className="text-slate-500 mt-1">Global office locations</p>
        </div>
        <button
          onClick={() => setShowForm(!showForm)}
          className="flex items-center gap-1.5 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium rounded-lg"
        >
          <Plus size={16} /> New Office
        </button>
      </div>

      {showForm && (
        <form onSubmit={create} className="bg-white rounded-xl border border-slate-200 p-6 mb-6 space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <input
              placeholder="Office name *"
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              required
              className="px-3 py-2 border border-slate-300 rounded-lg text-sm"
            />
            <select
              value={form.office_type}
              onChange={(e) => setForm({ ...form, office_type: e.target.value })}
              className="px-3 py-2 border border-slate-300 rounded-lg text-sm"
            >
              <option value="headquarters">Headquarters</option>
              <option value="regional">Regional</option>
              <option value="branch">Branch</option>
              <option value="remote_hub">Remote Hub</option>
            </select>
            <input
              placeholder="Country *"
              value={form.country}
              onChange={(e) => setForm({ ...form, country: e.target.value })}
              required
              className="px-3 py-2 border border-slate-300 rounded-lg text-sm"
            />
            <input
              placeholder="City"
              value={form.city}
              onChange={(e) => setForm({ ...form, city: e.target.value })}
              className="px-3 py-2 border border-slate-300 rounded-lg text-sm"
            />
          </div>
          <input
            placeholder="Address"
            value={form.address}
            onChange={(e) => setForm({ ...form, address: e.target.value })}
            className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
          />
          <input
            placeholder="Timezone (e.g. Africa/Nairobi)"
            value={form.timezone}
            onChange={(e) => setForm({ ...form, timezone: e.target.value })}
            className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
          />
          <button
            type="submit"
            className="px-4 py-2 bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-medium rounded-lg"
          >
            Create Office
          </button>
        </form>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {data?.map((o: any) => (
          <div key={o.id} className="bg-white rounded-xl border border-slate-200 p-5">
            <div className="flex items-start justify-between mb-2">
              <div>
                <div className="font-medium text-slate-900">{o.name}</div>
                <div className="text-xs text-slate-500 capitalize">{o.office_type.replace("_", " ")}</div>
              </div>
              <MapPin size={18} className="text-blue-600" />
            </div>
            <div className="text-sm text-slate-600 mb-3">
              {o.city && `${o.city}, `}{o.country}
            </div>
            <div className="flex items-center gap-1 text-sm text-slate-500">
              <Users size={14} /> {o.employee_count} employees
            </div>
          </div>
        ))}
        {data?.length === 0 && (
          <div className="col-span-2 text-center py-12 text-slate-400">No offices yet</div>
        )}
      </div>
    </div>
  );
}
