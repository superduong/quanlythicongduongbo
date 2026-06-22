"use client";

import { useState } from "react";
import { Calendar, Camera, MapPin, Cloud, Sparkles } from "lucide-react";
import { PageHeader } from "@/components/layout/PageHeader";

export default function WorklogsPage() {
  const [content, setContent] = useState("");

  return (
    <div className="bg-base-surface rounded-lg border border-base-border shadow-card">
      <div className="p-4 border-b border-base-border">
        <PageHeader title="Nhật ký thi công" />
      </div>

      <div className="p-4 grid grid-cols-1 lg:grid-cols-3 gap-5">
        <div className="lg:col-span-2 space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="text-xs font-medium text-base-muted uppercase tracking-wide">Ngày ghi</label>
              <input type="date" className="w-full border border-base-border rounded px-3 py-2 mt-1 text-sm" defaultValue="2026-05-20" />
            </div>
            <div>
              <label className="text-xs font-medium text-base-muted uppercase tracking-wide flex items-center gap-1">
                <Cloud size={12} /> Thời tiết
              </label>
              <select className="w-full border border-base-border rounded px-3 py-2 mt-1 text-sm">
                <option>Nắng</option>
                <option>Mưa nhẹ</option>
                <option>Mưa to</option>
              </select>
            </div>
          </div>
          <div>
            <label className="text-xs font-medium text-base-muted uppercase tracking-wide flex items-center gap-1">
              <MapPin size={12} /> GPS
            </label>
            <input type="text" placeholder="21.0285, 105.8542" className="w-full border border-base-border rounded px-3 py-2 mt-1 text-sm" />
          </div>
          <div>
            <label className="text-xs font-medium text-base-muted uppercase tracking-wide">Nội dung</label>
            <textarea
              rows={6}
              className="w-full border border-base-border rounded px-3 py-2 mt-1 text-sm"
              value={content}
              onChange={(e) => setContent(e.target.value)}
              placeholder="Mô tả công việc thực hiện trong ngày..."
            />
          </div>
          <div className="flex gap-2">
            <button type="button" className="btn-secondary">
              <Camera size={14} /> Upload ảnh
            </button>
            <button type="button" className="btn-secondary text-base-primary border-base-primary/30">
              <Sparkles size={14} /> AI sinh nhật ký
            </button>
            <button type="button" className="btn-primary">Lưu nhật ký</button>
          </div>
        </div>

        <div>
          <h2 className="text-sm font-semibold text-base-text flex items-center gap-2 mb-3">
            <Calendar size={16} /> Timeline
          </h2>
          <div className="space-y-2">
            {["20/05 - Đổ bê tông móng cầu", "19/05 - San lấp KM 12+500", "18/05 - Nghiệm thu hạng mục I"].map((t) => (
              <div key={t} className="text-sm p-3 border border-base-border rounded bg-base-bg">{t}</div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
