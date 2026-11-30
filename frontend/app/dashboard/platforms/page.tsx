"use client";
import { useQuery } from "@tanstack/react-query";
import api from "@/lib/api";
import { Badge } from "@/components/ui/Badge";
import { Layers } from "lucide-react";

export default function PlatformsPage() {
  const { data } = useQuery({
    queryKey: ["platforms"],
    queryFn: () => api.get("/platforms").then((r) => r.data.platforms),
  });

  return (
    <div className="max-w-5xl">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-slate-900">Platforms</h1>
        <p className="text-slate-500 mt-1">
          All Nexora products operate independently. This registry tracks them centrally.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {data?.map((p: any) => (
          <div key={p.id} className="bg-white rounded-xl border border-slate-200 p-5">
            <div className="flex items-start justify-between mb-3">
              <div className="flex items-center gap-2">
                <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center">
                  <Layers size={18} className="text-white" />
                </div>
                <div>
                  <div className="font-medium text-slate-900">{p.name}</div>
                  <div className="text-xs text-slate-500">{p.slug}</div>
                </div>
              </div>
              <Badge variant={p.status}>{p.status}</Badge>
            </div>
            <p className="text-sm text-slate-600">{p.description}</p>
          </div>
        ))}
        {data?.length === 0 && (
          <div className="col-span-2 text-center py-12 text-slate-400">No platforms registered</div>
        )}
      </div>
    </div>
  );
}
