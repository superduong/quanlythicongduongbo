import { PageHeader } from "@/components/layout/PageHeader";

export default function SettingsPage() {
  return (
    <div className="bg-base-surface rounded-lg border border-base-border shadow-card p-4">
      <PageHeader title="Cài đặt" />
      <p className="text-sm text-base-muted">Cấu hình dự án, người dùng, tích hợp AI và thông báo.</p>
    </div>
  );
}
