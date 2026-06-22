import { ReactNode } from "react";

/** Inline **bold** */
function renderInline(text: string): ReactNode[] {
  const parts = text.split(/(\*\*[^*]+\*\*)/g);
  return parts.map((part, i) => {
    if (part.startsWith("**") && part.endsWith("**")) {
      return (
        <strong key={i} className="font-semibold text-base-text">
          {part.slice(2, -2)}
        </strong>
      );
    }
    if (part.startsWith("_") && part.endsWith("_")) {
      return <em key={i} className="text-base-muted">{part.slice(1, -1)}</em>;
    }
    return <span key={i}>{part}</span>;
  });
}

function StatBadge({ label, value }: { label: string; value: string }) {
  return (
    <div className="inline-flex flex-col bg-white border border-base-border rounded-lg px-3 py-2 min-w-[100px] shadow-sm">
      <span className="text-[10px] uppercase tracking-wide text-base-muted">{label}</span>
      <span className="text-lg font-semibold text-base-primary">{value}</span>
    </div>
  );
}

/** Parse AI markdown-lite → readable UI blocks */
export function FormattedAssistantMessage({ content }: { content: string }) {
  const lines = content.split("\n");
  const blocks: ReactNode[] = [];
  let listItems: ReactNode[] = [];
  let key = 0;

  const flushList = () => {
    if (listItems.length > 0) {
      blocks.push(
        <ul key={key++} className="space-y-1.5 my-2 ml-1">
          {listItems}
        </ul>
      );
      listItems = [];
    }
  };

  for (const line of lines) {
    const trimmed = line.trim();
    if (!trimmed) {
      flushList();
      continue;
    }

    if (trimmed.startsWith("⚠️") || trimmed.toLowerCase().includes("openai hết quota")) {
      flushList();
      blocks.push(
        <div
          key={key++}
          className="flex gap-2 items-start bg-amber-50 border border-amber-200 text-amber-900 rounded-lg px-3 py-2.5 my-2 text-sm"
        >
          <span className="shrink-0">⚠️</span>
          <div>{renderInline(trimmed.replace(/^⚠️\s*/, ""))}</div>
        </div>
      );
      continue;
    }

    if (trimmed.startsWith("## ")) {
      flushList();
      blocks.push(
        <h3 key={key++} className="text-base font-bold text-base-text mt-4 mb-2 first:mt-0 flex items-center gap-2">
          <span className="w-1 h-5 rounded-full bg-base-gold shrink-0" />
          {trimmed.slice(3)}
        </h3>
      );
      continue;
    }

    if (trimmed.startsWith("### ")) {
      flushList();
      blocks.push(
        <h4 key={key++} className="text-sm font-semibold text-base-text mt-3 mb-1.5">
          {trimmed.slice(4)}
        </h4>
      );
      continue;
    }

    if (trimmed.startsWith("- ")) {
      const body = trimmed.slice(2);
      const isRisk = body.includes("rủi ro") || body.includes("high") || body.includes("chậm");
      listItems.push(
        <li
          key={key++}
          className={`flex gap-2 text-sm leading-relaxed pl-1 ${
            isRisk ? "text-red-700" : "text-base-text"
          }`}
        >
          <span
            className={`w-1.5 h-1.5 rounded-full mt-2 shrink-0 ${
              isRisk ? "bg-red-400" : "bg-base-gold"
            }`}
          />
          <span>{renderInline(body)}</span>
        </li>
      );
      continue;
    }

    flushList();

    // Highlight lines like "Tiến độ tổng: **42.5%**"
    const statMatch = trimmed.match(/^-\s*(.+?):\s*\*\*([^*]+)\*\*/);
    if (statMatch) {
      blocks.push(
        <div key={key++} className="inline-block mr-2 mb-2">
          <StatBadge label={statMatch[1].trim()} value={statMatch[2].trim()} />
        </div>
      );
      continue;
    }

    blocks.push(
      <p key={key++} className="text-sm leading-relaxed text-base-text my-1">
        {renderInline(trimmed)}
      </p>
    );
  }

  flushList();

  return (
    <div className="formatted-ai-message space-y-0.5">
      {blocks.length > 0 ? blocks : (
        <p className="text-sm text-base-text">{content}</p>
      )}
    </div>
  );
}
