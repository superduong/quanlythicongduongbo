"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Gauge,
  LayoutGrid,
  Power,
  FileText,
  FolderOpen,
  Plus,
  ChevronDown,
  ChevronRight,
  Search,
  FileSpreadsheet,
  ClipboardList,
  Warehouse,
  Bot,
  Settings,
} from "lucide-react";
import clsx from "clsx";
import { useState } from "react";
import { brand } from "@/lib/brand";
import { Logo } from "@/components/brand/Logo";

const mainNav = [
  { href: "/dashboard", label: "DASHBOARD", icon: Gauge },
  { href: "/dashboard?tab=sample", label: "DỰ ÁN MẪU", icon: LayoutGrid },
  { href: "/dashboard?tab=closed", label: "DỰ ÁN ĐÓNG", icon: Power },
];

const projectChildren = [
  { href: "/boq", label: "Khối lượng BOQ", icon: FileSpreadsheet },
  { href: "/worklogs", label: "Nhật ký thi công", icon: ClipboardList },
  { href: "/inventory", label: "Kho vật tư", icon: Warehouse },
  { href: "/ai-assistant", label: "AI Assistant", icon: Bot },
  { href: "/settings", label: "Cài đặt", icon: Settings },
];

export function Sidebar() {
  const pathname = usePathname();
  const [otherOpen, setOtherOpen] = useState(true);
  const [search, setSearch] = useState("");

  const isActive = (href: string) => {
    const path = href.split("?")[0];
    return pathname === path || pathname.startsWith(path + "/");
  };

  return (
    <aside
      className="fixed left-0 top-[calc(var(--topbar-height)+var(--modulebar-height))] bottom-0 w-[var(--sidebar-width)] bg-base-sidebar text-gray-300 flex flex-col z-40 overflow-y-auto"
    >
      {/* Logo */}
      <div className="px-3 pt-4 pb-2 border-b border-gray-600/30">
        <Link href="/dashboard" className="block hover:opacity-90 transition-opacity">
          <Logo variant="sidebar" className="object-left brightness-110" />
        </Link>
      </div>

      {/* Search */}
      <div className="p-3">
        <div className="relative">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
          <input
            type="text"
            placeholder="Tìm kiếm dự án"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-3 py-2 text-sm bg-base-sidebar-hover border border-gray-600/50 rounded text-gray-200 placeholder-gray-500 focus:outline-none focus:border-base-primary/60"
          />
        </div>
      </div>

      <nav className="flex-1 px-2 pb-4 space-y-0.5 text-[11px] font-semibold tracking-wider">
        {mainNav.map(({ href, label, icon: Icon }) => (
          <Link
            key={href}
            href={href}
            className={clsx(
              "flex items-center gap-2.5 px-3 py-2.5 rounded transition-colors",
              isActive(href)
                ? "bg-base-primary/20 text-white"
                : "text-gray-400 hover:bg-base-sidebar-hover hover:text-gray-200"
            )}
          >
            <Icon size={16} className="shrink-0 opacity-80" />
            <span>{label}</span>
          </Link>
        ))}

        {/* DỰ ÁN section */}
        <div className="pt-2">
          <div className="flex items-center justify-between px-3 py-2">
            <Link
              href="/dashboard"
              className={clsx(
                "flex items-center gap-2.5 flex-1",
                pathname === "/dashboard" ? "text-white" : "text-gray-400 hover:text-gray-200"
              )}
            >
              <FileText size={16} />
              <span>DỰ ÁN</span>
            </Link>
            <button
              type="button"
              className="p-1 text-gray-500 hover:text-white hover:bg-base-sidebar-hover rounded"
              title="Thêm dự án"
            >
              <Plus size={14} />
            </button>
          </div>

          {/* Sub items under projects */}
          <div className="ml-2 mt-0.5 space-y-0.5 border-l border-gray-600/40 pl-2">
            {projectChildren.map(({ href, label, icon: Icon }) => (
              <Link
                key={href}
                href={href}
                className={clsx(
                  "flex items-center gap-2 px-2 py-2 rounded text-[12px] font-medium tracking-normal transition-colors",
                  isActive(href)
                    ? "bg-base-primary text-white"
                    : "text-gray-400 hover:bg-base-sidebar-hover hover:text-gray-200"
                )}
              >
                <Icon size={14} />
                {label}
              </Link>
            ))}
          </div>
        </div>

        {/* Dự án khác */}
        <button
          type="button"
          onClick={() => setOtherOpen(!otherOpen)}
          className="w-full flex items-center gap-2 px-3 py-2.5 text-gray-400 hover:text-gray-200 hover:bg-base-sidebar-hover rounded"
        >
          <FolderOpen size={16} />
          <span className="flex-1 text-left">Dự án khác</span>
          {otherOpen ? <ChevronDown size={14} /> : <ChevronRight size={14} />}
        </button>
      </nav>

      <div className="p-3 border-t border-gray-600/40 text-[10px] text-gray-500">
        {brand.companyNameShort} {brand.version} · {brand.appName}
      </div>
    </aside>
  );
}
