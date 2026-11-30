"use client";
import { useQuery } from "@tanstack/react-query";
import { useMemo } from "react";
import ReactFlow, {
  Background, Controls, Node, Edge, Position,
} from "reactflow";
import "reactflow/dist/style.css";
import api from "@/lib/api";
import { OrgNode } from "@/lib/types";

const NODE_WIDTH = 220;
const NODE_HEIGHT = 90;
const H_GAP = 30;
const V_GAP = 80;

export default function OrgChartPage() {
  const { data, isLoading } = useQuery({
    queryKey: ["org-chart"],
    queryFn: () => api.get("/employees/org-chart").then((r) => r.data.org_chart as OrgNode[]),
  });

  const { nodes, edges } = useMemo(() => {
    if (!data) return { nodes: [], edges: [] };

    const nodes: Node[] = [];
    const edges: Edge[] = [];

    // Recursive layout — simple top-down tree
    function layout(node: OrgNode, x: number, y: number, parentId?: string): number {
      const id = node.id;
      const childCount = node.direct_reports.length;

      nodes.push({
        id,
        position: { x, y },
        data: {
          label: (
            <div className="text-center px-3 py-2">
              <div className="font-semibold text-sm text-slate-900">{node.full_name}</div>
              <div className="text-xs text-slate-600 mt-0.5">{node.job_title}</div>
              {node.department && (
                <div className="text-[10px] text-slate-400 mt-1">{node.department}</div>
              )}
            </div>
          ),
        },
        style: {
          width: NODE_WIDTH,
          height: NODE_HEIGHT,
          background: "white",
          border: "1px solid #cbd5e1",
          borderRadius: 8,
        },
        sourcePosition: Position.Bottom,
        targetPosition: Position.Top,
      });

      if (parentId) {
        edges.push({
          id: `${parentId}-${id}`,
          source: parentId,
          target: id,
          type: "smoothstep",
          style: { stroke: "#94a3b8" },
        });
      }

      if (childCount === 0) {
        return x + NODE_WIDTH + H_GAP;
      }

      const totalWidth = childCount * (NODE_WIDTH + H_GAP) - H_GAP;
      let childX = x - totalWidth / 2 + NODE_WIDTH / 2;

      for (const child of node.direct_reports) {
        layout(child, childX, y + NODE_HEIGHT + V_GAP, id);
        childX += NODE_WIDTH + H_GAP;
      }

      return x + NODE_WIDTH + H_GAP;
    }

    let xCursor = 0;
    for (const root of data) {
      layout(root, xCursor, 0);
      xCursor += 400;
    }

    return { nodes, edges };
  }, [data]);

  return (
    <div className="h-[calc(100vh-100px)]">
      <div className="mb-4">
        <h1 className="text-2xl font-bold text-slate-900">Organizational Chart</h1>
        <p className="text-slate-500 mt-1">Reporting structure across the entire company</p>
      </div>

      {isLoading ? (
        <div className="text-slate-500">Loading chart...</div>
      ) : nodes.length === 0 ? (
        <div className="text-center py-12 text-slate-400">
          No employees with reporting structure yet
        </div>
      ) : (
        <div className="h-[calc(100%-70px)] bg-slate-50 rounded-xl border border-slate-200">
          <ReactFlow nodes={nodes} edges={edges} fitView>
            <Background />
            <Controls />
          </ReactFlow>
        </div>
      )}
    </div>
  );
}
