"use client";

import Link from "next/link";
import {
  Bell,
  HelpCircle,
  Grid3x3,
  Mail,
  Sparkles,
  Youtube,
  ChevronDown,
} from "lucide-react";
import clsx from "clsx";
import { Logo } from "@/components/brand/Logo";

const MODULES = [
  { id: "office", label: "OFFICE" },
  { id: "work", label: "WORK" },
  { id: "crm", label: "CRM" },
  { id: "finance", label: "FINANCE" },
  { id: "hrm", label: "HRM" },
  { id: "admin", label: "ADMIN" },
];

interface TopBarProps {
  activeModule?: string;
  onModuleChange?: (id: string) => void;
}

export function TopBar({ activeModule = "work", onModuleChange }: TopBarProps) {
  return (
    <header className="fixed top-0 left-0 right-0 z-50 bg-white shadow-header">
      {/* Brand row */}
      <div className="h-[var(--topbar-height)] flex items-center justify-between px-4 border-b border-base-border">
        <Link
          href="/dashboard"
          className="flex items-center min-w-[var(--sidebar-width)] pl-1 hover:opacity-90 transition-opacity"
        >
          <Logo variant="compact" priority />
        </Link>

        <div className="flex items-center gap-1 text-base-muted">
          <button type="button" className="p-2 hover:bg-gray-100 rounded" title="Hướng dẫn">
            <Youtube size={18} />
          </button>
          <button type="button" className="p-2 hover:bg-gray-100 rounded" title="AI">
            <Sparkles size={18} />
          </button>
          <button type="button" className="p-2 hover:bg-gray-100 rounded relative" title="Thông báo">
            <Bell size={18} />
            <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-red-500 rounded-full" />
          </button>
          <button type="button" className="p-2 hover:bg-gray-100 rounded" title="Trợ giúp">
            <HelpCircle size={18} />
          </button>
          <button type="button" className="p-2 hover:bg-gray-100 rounded" title="Tin nhắn">
            <Mail size={18} />
          </button>
          <button type="button" className="p-2 hover:bg-gray-100 rounded" title="Ứng dụng">
            <Grid3x3 size={18} />
          </button>
          <div className="ml-2 w-8 h-8 rounded-full bg-gradient-to-br from-base-primary to-indigo-400 flex items-center justify-center text-white text-xs font-medium cursor-pointer">
            AD
          </div>
        </div>
      </div>

      {/* Module tabs — FastCons style */}
      <div className="h-[var(--modulebar-height)] flex items-stretch px-2 bg-white border-b border-base-border">
        {MODULES.map((m) => (
          <button
            key={m.id}
            type="button"
            onClick={() => onModuleChange?.(m.id)}
            className={clsx(
              "px-4 text-xs font-semibold tracking-wide flex items-center gap-1 transition-colors border-b-2 -mb-px",
              activeModule === m.id
                ? "text-base-gold-dark border-base-gold bg-base-gold/10"
                : "text-base-muted border-transparent hover:text-base-text hover:bg-gray-50"
            )}
          >
            {m.label}
            {m.id !== "admin" && <ChevronDown size={12} className="opacity-50" />}
          </button>
        ))}
      </div>
    </header>
  );
}
