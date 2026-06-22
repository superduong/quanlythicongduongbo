"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import { Send } from "lucide-react";
import { PageHeader } from "@/components/layout/PageHeader";
import { ChatMessage, type ChatMessageData } from "@/components/ai/ChatMessage";
import { TypingIndicator } from "@/components/ai/TypingIndicator";
import { chatAI, getAuthErrorMessage } from "@/lib/api";
import { brand } from "@/lib/brand";

const SUGGESTIONS = [
  "Vẽ biểu đồ tiến độ theo hạng mục",
  "Biểu đồ hạng mục chậm tiến độ",
  "Thống kê chi phí BOQ theo hạng mục",
  "Công trình nào đang chậm tiến độ?",
];

const DEMO_PROJECT = "00000000-0000-0000-0000-000000000001";

function newId() {
  return `msg-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`;
}

export default function AIAssistantPage() {
  const [messages, setMessages] = useState<ChatMessageData[]>([
    {
      id: "welcome",
      role: "assistant",
      content: `Xin chào! Tôi là **AI Assistant** của ${brand.companyName}.\n\nBạn có thể hỏi về:\n- Tiến độ & hạng mục chậm\n- Khối lượng BOQ đã hoàn thành\n- Dự báo vật tư & kho\n- Tổng hợp nhật ký thi công`,
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [loadingStep, setLoadingStep] = useState(0);
  const bottomRef = useRef<HTMLDivElement>(null);
  const scrollRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = useCallback((smooth = true) => {
    bottomRef.current?.scrollIntoView({ behavior: smooth ? "smooth" : "auto" });
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading, scrollToBottom]);

  useEffect(() => {
    if (!loading) return;
    const interval = setInterval(() => {
      setLoadingStep((s) => s + 1);
    }, 2200);
    return () => clearInterval(interval);
  }, [loading]);

  const send = async (text: string) => {
    if (!text.trim() || loading) return;

    const userMsg: ChatMessageData = {
      id: newId(),
      role: "user",
      content: text.trim(),
    };
    setMessages((m) => [...m, userMsg]);
    setInput("");
    setLoading(true);
    setLoadingStep(0);

    try {
      const res = await chatAI(DEMO_PROJECT, text);
      const assistantMsg: ChatMessageData = {
        id: newId(),
        role: "assistant",
        content: res.message ?? "",
        agentUsed: res.agent_used ?? undefined,
        chart: res.chart
          ? {
              chart_type: res.chart.chart_type,
              title: res.chart.title,
              metric_id: res.chart.metric_id,
              echarts_option: res.chart.echarts_option,
              insight: res.chart.insight,
            }
          : undefined,
        animate: true,
      };
      setMessages((m) => [...m, assistantMsg]);
    } catch (err) {
      setMessages((m) => [
        ...m,
        {
          id: newId(),
          role: "assistant",
          content: getAuthErrorMessage(err),
          animate: false,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const clearAnimate = (id: string) => {
    setMessages((msgs) =>
      msgs.map((m) => (m.id === id ? { ...m, animate: false } : m))
    );
  };

  return (
    <div className="bg-base-surface rounded-lg border border-base-border shadow-card flex flex-col min-h-[calc(100vh-140px)]">
      <div className="p-4 border-b border-base-border shrink-0">
        <PageHeader title="AI Project Assistant" />
        <p className="text-xs text-base-muted -mt-2">RAG · Semantic Layer · BI charts (ECharts)</p>
      </div>

      <div
        ref={scrollRef}
        className="flex-1 overflow-y-auto p-4 md:p-5 space-y-5 min-h-[400px] scroll-smooth"
      >
        {messages.map((msg) => (
          <ChatMessage
            key={msg.id}
            message={msg}
            onAnimateComplete={() => clearAnimate(msg.id)}
          />
        ))}
        {loading && <TypingIndicator step={loadingStep} />}
        <div ref={bottomRef} className="h-1" />
      </div>

      <div className="p-4 border-t border-base-border bg-gradient-to-t from-base-bg/80 to-white shrink-0">
        <div className="flex flex-wrap gap-2 mb-3">
          {SUGGESTIONS.map((s) => (
            <button
              key={s}
              type="button"
              disabled={loading}
              onClick={() => send(s)}
              className="text-xs px-3 py-1.5 rounded-full border border-base-border bg-white hover:border-base-gold hover:text-base-gold-dark transition-all disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {s}
            </button>
          ))}
        </div>
        <div className="flex gap-2 items-end">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                send(input);
              }
            }}
            disabled={loading}
            placeholder={loading ? "Đang xử lý..." : "Hỏi về tiến độ, vật tư, chi phí..."}
            className="flex-1 border border-base-border rounded-xl px-4 py-3 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-base-gold/40 disabled:bg-gray-50 transition-shadow"
          />
          <button
            type="button"
            onClick={() => send(input)}
            disabled={loading || !input.trim()}
            className="btn-primary px-4 py-3 rounded-xl disabled:opacity-50 transition-transform active:scale-95"
          >
            <Send size={18} className={loading ? "opacity-50" : ""} />
          </button>
        </div>
      </div>
    </div>
  );
}
