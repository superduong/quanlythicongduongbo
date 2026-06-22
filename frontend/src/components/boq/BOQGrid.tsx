"use client";

import { useCallback, useMemo, useRef, useState } from "react";
import { AgGridReact } from "ag-grid-react";
import type { ColDef, GridReadyEvent, RowClassParams } from "ag-grid-community";
import "ag-grid-community/styles/ag-grid.css";
import "ag-grid-community/styles/ag-theme-alpine.css";

export interface BOQRow {
  id: string;
  item_code?: string;
  category?: string;
  work_item: string;
  unit?: string;
  quantity?: number;
  unit_price?: number;
  total_amount?: number;
  norm_code?: string;
  progress_pct?: number;
  level?: number;
  is_group?: boolean;
  cell_style?: { bg_color?: string; font_bold?: boolean };
}

interface BOQGridProps {
  rows: BOQRow[];
  onUpload?: (file: File) => void;
  loading?: boolean;
}

export function BOQGrid({ rows, onUpload, loading }: BOQGridProps) {
  const gridRef = useRef<AgGridReact>(null);
  const [quickFilter, setQuickFilter] = useState("");

  const columnDefs = useMemo<ColDef<BOQRow>[]>(
    () => [
      { field: "item_code", headerName: "Mã", width: 90, pinned: "left" },
      { field: "category", headerName: "Hạng mục", width: 160 },
      {
        field: "work_item",
        headerName: "Công tác",
        flex: 2,
        minWidth: 280,
        cellClassRules: {
          "boq-level-1": (p) => (p.data?.level ?? 0) === 1,
          "boq-level-2": (p) => (p.data?.level ?? 0) === 2,
          "boq-level-3": (p) => (p.data?.level ?? 0) >= 3,
        },
      },
      { field: "unit", headerName: "ĐVT", width: 70 },
      {
        field: "quantity",
        headerName: "Khối lượng",
        width: 110,
        type: "numericColumn",
        valueFormatter: (p) => (p.value != null ? Number(p.value).toLocaleString("vi-VN") : ""),
      },
      {
        field: "unit_price",
        headerName: "Đơn giá",
        width: 120,
        type: "numericColumn",
        valueFormatter: (p) => (p.value != null ? Number(p.value).toLocaleString("vi-VN") : ""),
      },
      {
        field: "total_amount",
        headerName: "Thành tiền",
        width: 130,
        type: "numericColumn",
        valueFormatter: (p) => (p.value != null ? Number(p.value).toLocaleString("vi-VN") : ""),
      },
      { field: "norm_code", headerName: "Mã ĐM", width: 90 },
      {
        field: "progress_pct",
        headerName: "Tiến độ %",
        width: 100,
        cellRenderer: (p: { value?: number }) => {
          const v = p.value ?? 0;
          return (
            <div className="flex items-center gap-1 h-full">
              <div className="flex-1 bg-slate-200 rounded h-2">
                <div className="bg-green-500 h-2 rounded" style={{ width: `${v}%` }} />
              </div>
              <span className="text-xs">{v}%</span>
            </div>
          );
        },
      },
    ],
    []
  );

  const defaultColDef = useMemo<ColDef>(() => ({ sortable: true, resizable: true, filter: true }), []);

  const getRowClass = useCallback((params: RowClassParams<BOQRow>) => {
    if (params.data?.is_group) return "boq-group-row";
    return "";
  }, []);

  const getRowStyle = useCallback((params: RowClassParams<BOQRow>) => {
    const bg = params.data?.cell_style?.bg_color;
    if (bg) return { backgroundColor: bg };
    return undefined;
  }, []);

  const onGridReady = useCallback((e: GridReadyEvent) => {
    e.api.sizeColumnsToFit();
  }, []);

  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center gap-3 p-3 bg-base-bg border-b border-base-border">
        <input
          type="text"
          placeholder="Tìm kiếm công tác..."
          className="border border-base-border rounded px-3 py-2 text-sm flex-1 max-w-xs bg-white"
          value={quickFilter}
          onChange={(e) => {
            setQuickFilter(e.target.value);
            gridRef.current?.api.setGridOption("quickFilterText", e.target.value);
          }}
        />
        {onUpload && (
          <label className="cursor-pointer btn-primary">
            Import Excel BOQ
            <input
              type="file"
              accept=".xlsx,.xls"
              className="hidden"
              onChange={(e) => e.target.files?.[0] && onUpload(e.target.files[0])}
            />
          </label>
        )}
        <span className="text-sm text-slate-500">{rows.length} dòng</span>
      </div>
      <div className="ag-theme-alpine ag-theme-base flex-1 w-full" style={{ height: "calc(100vh - 220px)" }}>
        <AgGridReact
          ref={gridRef}
          rowData={rows}
          columnDefs={columnDefs}
          defaultColDef={defaultColDef}
          getRowClass={getRowClass}
          getRowStyle={getRowStyle}
          onGridReady={onGridReady}
          rowBuffer={20}
          rowModelType="clientSide"
          animateRows
          suppressRowClickSelection
          enableCellTextSelection
        />
      </div>
    </div>
  );
}
