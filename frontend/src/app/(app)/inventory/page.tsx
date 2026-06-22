"use client";

import { PageHeader } from "@/components/layout/PageHeader";

const MATERIALS = [
  { name: "Xi măng PCB40", stock: 50, min: 50, unit: "tấn", status: "warning" },
  { name: "Đá 1x2", stock: 320, min: 100, unit: "m3", status: "ok" },
  { name: "Cát vàng", stock: 180, min: 150, unit: "m3", status: "ok" },
  { name: "Nhựa đường 60/70", stock: 15, min: 20, unit: "tấn", status: "critical" },
  { name: "Thép D10", stock: 45, min: 30, unit: "tấn", status: "ok" },
];

export default function InventoryPage() {
  return (
    <div className="bg-base-surface rounded-lg border border-base-border shadow-card">
      <div className="p-4 border-b border-base-border">
        <PageHeader title="Quản lý kho vật tư" />
        <div className="flex gap-2 mt-2">
          <button type="button" className="btn-primary">+ Nhập kho</button>
          <button type="button" className="btn-secondary bg-amber-50 border-amber-200 text-amber-800">− Xuất kho</button>
          <button type="button" className="btn-secondary">↔ Điều chuyển</button>
        </div>
      </div>

      <div className="p-4 overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="text-left text-base-muted border-b border-base-border">
              <th className="pb-3 font-medium">Vật tư</th>
              <th className="pb-3 font-medium text-right">Tồn kho</th>
              <th className="pb-3 font-medium text-right">Tối thiểu</th>
              <th className="pb-3 font-medium text-center">Trạng thái</th>
            </tr>
          </thead>
          <tbody>
            {MATERIALS.map((m) => (
              <tr key={m.name} className="border-b border-base-border/80 hover:bg-base-bg">
                <td className="py-3 font-medium">{m.name}</td>
                <td className="py-3 text-right">{m.stock} {m.unit}</td>
                <td className="py-3 text-right text-base-muted">{m.min}</td>
                <td className="py-3 text-center">
                  <span className={`px-2 py-0.5 rounded text-xs font-medium ${
                    m.status === "ok" ? "bg-green-100 text-green-700" :
                    m.status === "warning" ? "bg-amber-100 text-amber-700" :
                    "bg-red-100 text-red-700"
                  }`}>
                    {m.status === "ok" ? "Đủ" : m.status === "warning" ? "Sắp hết" : "Thiếu"}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
