"use client";

import { ReactNode } from "react";
import {
  RefreshCw,
  ChevronDown,
  Calendar,
  ArrowUpDown,
  Plus,
  Zap,
} from "lucide-react";

interface PageHeaderProps {
  title: string;
  onReload?: () => void;
  primaryAction?: { label: string; onClick?: () => void };
  children?: ReactNode;
}

export function PageHeader({ title, onReload, primaryAction, children }: PageHeaderProps) {
  return (
    <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
      <h1 className="text-lg font-semibold text-base-text">{title}</h1>

      <div className="flex flex-wrap items-center gap-2">
        <button type="button" className="btn-secondary">
          Xem nhanh
          <ChevronDown size={14} />
        </button>
        <button type="button" className="btn-secondary" onClick={onReload}>
          <RefreshCw size={14} />
          Tải lại
        </button>
        <div className="flex items-center border border-base-border rounded bg-white overflow-hidden">
          <span className="px-2 text-base-muted">
            <ArrowUpDown size={14} />
          </span>
          <select className="text-sm px-2 py-1.5 border-0 bg-transparent focus:outline-none text-base-text">
            <option>Tên dự án</option>
            <option>Ngày tạo</option>
            <option>Tiến độ</option>
          </select>
        </div>
        <button type="button" className="btn-secondary">
          <Calendar size={14} />
          Mọi lúc
          <ChevronDown size={14} />
        </button>
        {children}
        {primaryAction && (
          <button type="button" className="btn-primary" onClick={primaryAction.onClick}>
            <Plus size={16} />
            {primaryAction.label}
          </button>
        )}
        <button type="button" className="btn-primary">
          <Zap size={14} />
          Tiện ích
          <ChevronDown size={14} />
        </button>
      </div>
    </div>
  );
}
