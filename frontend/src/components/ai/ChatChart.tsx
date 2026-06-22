"use client";

import dynamic from "next/dynamic";
import { useMemo } from "react";
import type { EChartsOption } from "echarts";

const ReactECharts = dynamic(() => import("echarts-for-react"), { ssr: false });

export interface ChartSpec {
  chart_type: string;
  title: string;
  metric_id: string;
  echarts_option: EChartsOption;
  insight?: string | null;
}

interface ChatChartProps {
  chart: ChartSpec;
}

export function ChatChart({ chart }: ChatChartProps) {
  const option = useMemo(() => chart.echarts_option, [chart.echarts_option]);

  return (
    <div className="mt-3 rounded-xl border border-base-border bg-base-bg/40 overflow-hidden">
      <div className="px-3 py-2 border-b border-base-border bg-white/80">
        <p className="text-xs font-medium text-base-text">{chart.title}</p>
        <p className="text-[10px] text-base-muted">{chart.chart_type} · {chart.metric_id}</p>
      </div>
      <div className="p-2 bg-white">
        <ReactECharts
          option={option}
          style={{ height: 320, width: "100%" }}
          opts={{ renderer: "canvas" }}
          notMerge
        />
      </div>
    </div>
  );
}
