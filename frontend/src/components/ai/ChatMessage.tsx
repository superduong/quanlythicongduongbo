"use client";

import { useEffect, useState } from "react";
import { Bot, User, Sparkles } from "lucide-react";
import clsx from "clsx";
import { FormattedAssistantMessage } from "./formatMessage";
import { ChatChart, type ChartSpec } from "./ChatChart";

export interface ChatMessageData {
  id: string;
  role: "user" | "assistant";
  content: string;
  agentUsed?: string;
  animate?: boolean;
  chart?: ChartSpec;
}

interface ChatMessageProps {
  message: ChatMessageData;
  onAnimateComplete?: () => void;
}

/** Typewriter — reveal by chunks for smooth feel */
function useRevealText(fullText: string, enabled: boolean, onComplete?: () => void) {
  const [visible, setVisible] = useState(enabled ? "" : fullText);

  useEffect(() => {
    if (!enabled) {
      setVisible(fullText);
      return;
    }
    setVisible("");
    const tokens = fullText.split(/(\s+)/);
    const chunk = Math.max(2, Math.ceil(tokens.length / 45));
    let index = 0;
    const timer = setInterval(() => {
      index = Math.min(index + chunk, tokens.length);
      setVisible(tokens.slice(0, index).join(""));
      if (index >= tokens.length) {
        setVisible(fullText);
        clearInterval(timer);
        onComplete?.();
      }
    }, 20);
    return () => clearInterval(timer);
  }, [fullText, enabled, onComplete]);

  return visible;
}

export function ChatMessage({ message, onAnimateComplete }: ChatMessageProps) {
  const isUser = message.role === "user";
  const revealed = useRevealText(
    message.content,
    !!message.animate && !isUser,
    onAnimateComplete
  );

  if (isUser) {
    return (
      <div className="flex gap-3 justify-end animate-slide-up">
        <div className="max-w-[78%] rounded-2xl rounded-br-md px-4 py-3 text-sm bg-base-primary text-white shadow-md">
          {message.content}
        </div>
        <div className="w-8 h-8 rounded-full bg-base-primary/20 flex items-center justify-center shrink-0">
          <User className="text-base-primary" size={18} />
        </div>
      </div>
    );
  }

  return (
    <div className="flex gap-3 items-start animate-slide-up">
      <div className="w-8 h-8 rounded-full bg-base-gold/15 flex items-center justify-center shrink-0">
        <Bot className="text-base-gold-dark" size={18} />
      </div>
      <div className="flex flex-col max-w-[85%] min-w-0">
        {message.agentUsed && (
          <span className="inline-flex items-center gap-1 text-[10px] font-medium text-base-muted mb-1.5 w-fit px-2 py-0.5 rounded-full bg-white border border-base-border">
            <Sparkles size={10} className="text-base-gold" />
            {message.agentUsed}
          </span>
        )}
        <div
          className={clsx(
            "rounded-2xl rounded-bl-md px-4 py-3 border shadow-sm transition-opacity duration-300",
            "bg-white border-base-border",
            message.animate && revealed.length < message.content.length && "opacity-95"
          )}
        >
          <FormattedAssistantMessage content={revealed} />
          {message.animate && revealed.length < message.content.length && (
            <span className="inline-block w-0.5 h-4 bg-base-gold ml-0.5 align-middle animate-blink-cursor" />
          )}
          {message.chart && (!message.animate || revealed.length >= message.content.length) && (
            <ChatChart chart={message.chart} />
          )}
        </div>
      </div>
    </div>
  );
}
