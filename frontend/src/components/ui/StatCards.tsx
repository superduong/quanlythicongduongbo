"use client";

interface StatItem {
  label: string;
  count: number;
  percent: number;
  color: string;
}

interface StatCardProps {
  total: number;
  items: StatItem[];
}

function StatCard({ total, items }: StatCardProps) {
  return (
    <div className="flex-1 min-w-[280px] bg-base-stat rounded-lg overflow-hidden flex shadow-card">
      <div className="w-24 shrink-0 flex items-center justify-center bg-base-stat-dark">
        <div className="w-14 h-14 rounded-full border-2 border-white/40 flex items-center justify-center">
          <span className="text-2xl font-light text-white">{total}</span>
        </div>
      </div>
      <div className="flex-1 py-3 px-4 flex flex-wrap gap-x-6 gap-y-2 content-center">
        {items.map((item) => (
          <div key={item.label} className="flex items-center gap-2 text-white text-xs">
            <span
              className="w-3 h-3 rounded-sm shrink-0"
              style={{ backgroundColor: item.color }}
            />
            <span className="opacity-95">{item.label}</span>
            <span className="font-semibold">{item.count}</span>
            <span className="opacity-75">({item.percent}%)</span>
          </div>
        ))}
      </div>
    </div>
  );
}

const STATUS_ITEMS: StatItem[] = [
  { label: "Kế hoạch", count: 2, percent: 40, color: "#60A5FA" },
  { label: "Đang làm", count: 1, percent: 20, color: "#3B82F6" },
  { label: "Tạm dừng", count: 0, percent: 0, color: "#F59E0B" },
  { label: "Hoàn thành", count: 2, percent: 40, color: "#86EFAC" },
];

const HEALTH_ITEMS: StatItem[] = [
  { label: "Bình thường", count: 3, percent: 60, color: "#60A5FA" },
  { label: "Tăng tốc", count: 0, percent: 0, color: "#FACC15" },
  { label: "Lưu ý", count: 1, percent: 20, color: "#818CF8" },
  { label: "Rủi ro", count: 0, percent: 0, color: "#FB923C" },
  { label: "Chậm trễ", count: 1, percent: 20, color: "#F87171" },
];

export function ProjectStatCards() {
  return (
    <div className="flex flex-wrap gap-3 mb-4">
      <StatCard total={5} items={STATUS_ITEMS} />
      <StatCard total={5} items={HEALTH_ITEMS} />
    </div>
  );
}
