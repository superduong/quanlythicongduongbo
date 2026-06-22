"use client";

import { PageHeader } from "@/components/layout/PageHeader";
import { ProjectStatCards } from "@/components/ui/StatCards";
import Link from "next/link";

const DEMO_PROJECTS = [
  {
    id: "1",
    name: "Đường cao tốc Bắc Nam - Giai đoạn 1",
    code: "DA-2024-001",
    status: "Đang làm",
    health: "Chậm trễ",
    progress: 42.5,
  },
  {
    id: "2",
    name: "Cầu vượt Ngã tư Hàng Xanh",
    code: "DA-2024-002",
    status: "Kế hoạch",
    health: "Bình thường",
    progress: 0,
  },
  {
    id: "3",
    name: "Mở rộng QL1A đoạn KM 45-78",
    code: "DA-2023-015",
    status: "Hoàn thành",
    health: "Bình thường",
    progress: 100,
  },
];

const statusColor: Record<string, string> = {
  "Kế hoạch": "bg-blue-100 text-blue-700",
  "Đang làm": "bg-indigo-100 text-indigo-700",
  "Tạm dừng": "bg-amber-100 text-amber-700",
  "Hoàn thành": "bg-green-100 text-green-700",
};

const healthColor: Record<string, string> = {
  "Bình thường": "bg-blue-50 text-blue-600",
  "Lưu ý": "bg-violet-100 text-violet-700",
  "Rủi ro": "bg-orange-100 text-orange-700",
  "Chậm trễ": "bg-red-100 text-red-700",
};

export default function DashboardPage() {
  return (
    <div className="bg-base-surface rounded-lg border border-base-border shadow-card min-h-[calc(100vh-140px)]">
      <div className="p-4 border-b border-base-border">
        <PageHeader
          title="Danh sách dự án"
          primaryAction={{ label: "Dự án" }}
        />
        <ProjectStatCards />
      </div>

      <div className="p-4">
        {DEMO_PROJECTS.length === 0 ? (
          <p className="text-center text-base-muted py-16 text-sm">Không có dự án nào!</p>
        ) : (
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-base-muted border-b border-base-border">
                <th className="pb-3 font-medium">Mã dự án</th>
                <th className="pb-3 font-medium">Tên dự án</th>
                <th className="pb-3 font-medium">Trạng thái</th>
                <th className="pb-3 font-medium">Sức khỏe</th>
                <th className="pb-3 font-medium text-right">Tiến độ</th>
                <th className="pb-3 w-24" />
              </tr>
            </thead>
            <tbody>
              {DEMO_PROJECTS.map((p) => (
                <tr
                  key={p.id}
                  className="border-b border-base-border/80 hover:bg-base-primary/5 transition-colors"
                >
                  <td className="py-3 text-base-muted font-mono text-xs">{p.code}</td>
                  <td className="py-3 font-medium text-base-text">{p.name}</td>
                  <td className="py-3">
                    <span className={`px-2 py-0.5 rounded text-xs ${statusColor[p.status]}`}>
                      {p.status}
                    </span>
                  </td>
                  <td className="py-3">
                    <span className={`px-2 py-0.5 rounded text-xs ${healthColor[p.health]}`}>
                      {p.health}
                    </span>
                  </td>
                  <td className="py-3 text-right">
                    <div className="flex items-center justify-end gap-2">
                      <div className="w-20 h-1.5 bg-gray-200 rounded-full overflow-hidden">
                        <div
                          className="h-full bg-base-accent rounded-full"
                          style={{ width: `${p.progress}%` }}
                        />
                      </div>
                      <span className="text-xs text-base-muted w-10">{p.progress}%</span>
                    </div>
                  </td>
                  <td className="py-3 text-right">
                    <Link
                      href="/boq"
                      className="text-xs text-base-primary hover:underline font-medium"
                    >
                      Mở →
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
