"use client";

import { useState } from "react";
import { BOQGrid, type BOQRow } from "@/components/boq/BOQGrid";
import { PageHeader } from "@/components/layout/PageHeader";
import { getBOQItems, uploadBOQ } from "@/lib/api";

const DEMO_PROJECT_ID = "00000000-0000-0000-0000-000000000001";

const DEMO_ROWS: BOQRow[] = [
  { id: "1", category: "I", work_item: "Công tác chuẩn bị mặt bằng", level: 0, is_group: true },
  { id: "2", item_code: "1.1", work_item: "San lấp nền đường", unit: "m3", quantity: 15000, unit_price: 85000, total_amount: 1275000000, norm_code: "AE.11111", progress_pct: 45, level: 1 },
  { id: "3", item_code: "1.2", work_item: "Đào đắp đất thông thường", unit: "m3", quantity: 8000, unit_price: 42000, total_amount: 336000000, norm_code: "AE.22222", progress_pct: 60, level: 1 },
  { id: "4", category: "II", work_item: "Công tác kết cấu", level: 0, is_group: true },
  { id: "5", item_code: "2.1", work_item: "Đổ bê tông móng cầu M300", unit: "m3", quantity: 500, unit_price: 1200000, total_amount: 600000000, norm_code: "AF.33333", progress_pct: 20, level: 1 },
];

export default function BOQPage() {
  const [rows, setRows] = useState<BOQRow[]>(DEMO_ROWS);
  const [loading, setLoading] = useState(false);
  const [importStatus, setImportStatus] = useState<string | null>(null);

  const handleUpload = async (file: File) => {
    setLoading(true);
    setImportStatus("Đang upload...");
    try {
      const job = await uploadBOQ(DEMO_PROJECT_ID, file);
      setImportStatus(`Import: ${job.status} — ${job.file_name}`);
      const result = await getBOQItems(DEMO_PROJECT_ID);
      if (result.data?.length) setRows(result.data);
    } catch {
      setImportStatus("Lỗi upload — kiểm tra API Gateway");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-base-surface rounded-lg border border-base-border shadow-card flex flex-col min-h-[calc(100vh-140px)]">
      <div className="p-4 border-b border-base-border shrink-0">
        <PageHeader title="Khối lượng BOQ" />
        {importStatus && (
          <p className="text-xs text-base-primary mt-1">{importStatus}</p>
        )}
      </div>
      <div className="flex-1 min-h-0">
        <BOQGrid rows={rows} onUpload={handleUpload} loading={loading} />
      </div>
    </div>
  );
}
