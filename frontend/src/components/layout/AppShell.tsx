"use client";

import { useState } from "react";
import { TopBar } from "./TopBar";
import { Sidebar } from "./Sidebar";

export function AppShell({ children }: { children: React.ReactNode }) {
  const [activeModule, setActiveModule] = useState("work");

  return (
    <div className="min-h-screen bg-base-bg">
      <TopBar activeModule={activeModule} onModuleChange={setActiveModule} />
      <Sidebar />
      <main
        className="ml-[var(--sidebar-width)] pt-[calc(var(--topbar-height)+var(--modulebar-height))] min-h-screen"
      >
        {activeModule !== "work" ? (
          <div className="p-4 md:p-5">
            <div className="bg-base-surface rounded-lg border border-base-border p-12 text-center text-base-muted">
              Module <strong className="text-base-text uppercase">{activeModule}</strong> — chọn tab{" "}
              <button
                type="button"
                onClick={() => setActiveModule("work")}
                className="text-base-primary font-medium hover:underline"
              >
                WORK
              </button>{" "}
              để quản lý thi công.
            </div>
          </div>
        ) : (
          <div className="p-4 md:p-5">{children}</div>
        )}
      </main>
    </div>
  );
}
