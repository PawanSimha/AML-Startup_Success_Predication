"use client";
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

interface SectionHeaderProps {
  title: string;
  description: string;
  icon?: React.ReactNode;
  className?: string;
}

export function SectionHeader({ title, description, icon, className }: SectionHeaderProps) {
  return (
    <div className={cn("mb-6", className)}>
      <div className="flex items-center gap-3 mb-2">
        {icon && <span className="text-primary shrink-0">{icon}</span>}
        <h2 className="text-xl sm:text-2xl font-bold tracking-tight">{title}</h2>
      </div>
      <p className="text-sm text-muted-foreground max-w-3xl leading-relaxed">
        {description}
      </p>
    </div>
  );
}

