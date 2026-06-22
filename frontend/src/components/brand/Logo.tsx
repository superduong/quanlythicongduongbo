"use client";

import Image from "next/image";
import clsx from "clsx";
import { brand } from "@/lib/brand";

type LogoVariant = "compact" | "sidebar" | "login";

const sizes: Record<LogoVariant, { width: number; height: number; className: string }> = {
  compact: { width: 140, height: 40, className: "h-9 w-auto max-w-[160px]" },
  sidebar: { width: 180, height: 52, className: "h-11 w-auto max-w-[200px]" },
  login: { width: 260, height: 90, className: "h-auto w-full max-w-[280px] mx-auto" },
};

interface LogoProps {
  variant?: LogoVariant;
  className?: string;
  priority?: boolean;
}

export function Logo({ variant = "compact", className, priority }: LogoProps) {
  const s = sizes[variant];
  return (
    <Image
      src={brand.logoSrc}
      alt={`${brand.companyNameEn} — ${brand.slogan}`}
      width={s.width}
      height={s.height}
      priority={priority ?? variant === "login"}
      className={clsx("object-contain object-left", s.className, className)}
    />
  );
}
