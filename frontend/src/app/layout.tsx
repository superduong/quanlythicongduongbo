import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin", "vietnamese"], display: "swap" });

export const metadata: Metadata = {
  title: "TPT Work | Công ty Tấn Phúc Tiến — Quản lý thi công",
  description: "Hệ thống quản lý thi công hạ tầng giao thông — Công ty Tấn Phúc Tiến",
  icons: { icon: "/brand/tpt-logo.png", apple: "/brand/tpt-logo.png" },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="vi">
      <body className={inter.className}>{children}</body>
    </html>
  );
}
