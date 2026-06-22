"use client";

import { Bot } from "lucide-react";

const STEPS = ["Đang phân tích câu hỏi", "Truy vấn dữ liệu dự án", "Tổng hợp báo cáo"];

export function TypingIndicator({ step = 0 }: { step?: number }) {
  const label = STEPS[step % STEPS.length];

  return (
    <div className="flex gap-3 items-start animate-fade-in">
      <div className="w-8 h-8 rounded-full bg-base-gold/15 flex items-center justify-center shrink-0 ring-2 ring-base-gold/20">
        <Bot className="text-base-gold-dark animate-pulse-soft" size={18} />
      </div>
      <div className="bg-base-bg border border-base-border rounded-xl px-4 py-3 shadow-sm min-w-[200px]">
        <p className="text-xs text-base-muted mb-2 transition-all duration-500">{label}...</p>
        <div className="flex items-center gap-1.5 h-5">
          <span className="typing-dot" style={{ animationDelay: "0ms" }} />
          <span className="typing-dot" style={{ animationDelay: "160ms" }} />
          <span className="typing-dot" style={{ animationDelay: "320ms" }} />
        </div>
        <div className="mt-3 h-1 rounded-full bg-gray-100 overflow-hidden">
          <div className="h-full w-1/3 rounded-full bg-gradient-to-r from-base-gold/40 via-base-gold to-base-gold/40 animate-shimmer-bar" />
        </div>
      </div>
    </div>
  );
}
