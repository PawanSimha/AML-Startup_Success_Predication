/**
 * StartupIQ --- AI-powered startup success prediction with explainable intelligence.
 * Copyright (C) 2026 PawanSimha
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <https://www.gnu.org/licenses/>.
 */

import { cn } from "@/lib/utils";

interface StatusDotProps {
  status: "online" | "offline" | "degraded";
  className?: string;
}

export function StatusDot({ status, className }: StatusDotProps) {
  return (
    <span
      className={cn(
        "inline-block h-2 w-2 rounded-full",
        status === "online" && "bg-emerald-500 shadow-[0_0_8px_rgba(16,185,129,0.5)]",
        status === "degraded" && "bg-amber-500 shadow-[0_0_8px_rgba(245,158,11,0.5)]",
        status === "offline" && "bg-red-500 shadow-[0_0_8px_rgba(239,68,68,0.5)]",
        className,
      )}
    />
  );
}
