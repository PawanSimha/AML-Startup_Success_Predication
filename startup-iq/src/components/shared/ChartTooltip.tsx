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

import { motion, AnimatePresence } from "framer-motion";
import { useEffect, useRef, useState, useCallback } from "react";

type FormatterType = "percent" | "currency" | "count" | "decimal" | "label";

interface ChartTooltipProps {
  active?: boolean;
  payload?: Array<{
    name?: string;
    value?: number;
    color?: string;
    dataKey?: string;
    payload?: Record<string, unknown>;
  }>;
  label?: string;
  formatter?: FormatterType;
  labelFormatter?: (label: string) => string;
}

const formatters: Record<FormatterType, (v: number) => string> = {
  percent: (v) => `${(v * 100).toFixed(1)}%`,
  currency: (v) => {
    if (v >= 1_000_000_000) return `$${(v / 1_000_000_000).toFixed(1)}B`;
    if (v >= 1_000_000) return `$${(v / 1_000_000).toFixed(1)}M`;
    if (v >= 1_000) return `$${(v / 1_000).toFixed(1)}K`;
    return `$${v.toFixed(0)}`;
  },
  count: (v) => v.toLocaleString("en-US"),
  decimal: (v) => v.toFixed(4),
  label: (v) => String(v),
};

function formatValue(value: number, type?: FormatterType): string {
  if (type && formatters[type]) return formatters[type](value);
  if (Math.abs(value) >= 1000000) return formatters.count(value);
  if (Number.isInteger(value)) return formatters.count(value);
  return formatters.decimal(value);
}

export function ChartTooltip({ active, payload, label, formatter, labelFormatter }: ChartTooltipProps) {
  if (!active || !payload || payload.length === 0) return null;

  return (
    <motion.div
      initial={{ opacity: 0, y: 6, scale: 0.96 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.15, ease: "easeOut" }}
      className="bg-popover/95 backdrop-blur-md border border-border/50 rounded-xl shadow-2xl p-3.5 min-w-[150px] max-w-[260px]"
    >
      {label && (
        <p className="text-xs font-medium text-muted-foreground mb-1.5 pb-1.5 border-b border-border/40">
          {labelFormatter ? labelFormatter(label) : label}
        </p>
      )}
      <div className="space-y-1">
        {payload.map((entry, i) => {
          const val = entry.value ?? 0;
          return (
            <div key={i} className="flex items-center justify-between gap-3">
              <div className="flex items-center gap-1.5 min-w-0">
                {entry.color && (
                  <span
                    className="shrink-0 rounded-full"
                    style={{ width: 8, height: 8, background: entry.color }}
                  />
                )}
                <span className="text-xs text-muted-foreground truncate max-w-[140px]">
                  {entry.name ?? entry.dataKey ?? ""}
                </span>
              </div>
              <span className="text-sm font-semibold tabular-nums whitespace-nowrap">
                {formatValue(val, formatter)}
              </span>
            </div>
          );
        })}
      </div>
    </motion.div>
  );
}

export interface FloatingTooltipProps {
  visible: boolean;
  x: number;
  y: number;
  label: string;
  value: string;
  color?: string;
  subtitle?: string;
  children?: React.ReactNode;
}

export function FloatingTooltip({ visible, x, y, label, value, color, subtitle, children }: FloatingTooltipProps) {
  const ref = useRef<HTMLDivElement>(null);
  const [offset, setOffset] = useState({ x: 0, y: 0 });

  useEffect(() => {
    if (!visible || !ref.current) return;
    const el = ref.current;
    const rect = el.getBoundingClientRect();
    const vw = window.innerWidth;
    const vh = window.innerHeight;
    let ox = 12;
    let oy = -rect.height / 2;
    if (x + ox + rect.width > vw - 8) ox = -rect.width - 12;
    if (y + oy < 8) oy = 8;
    if (y + oy + rect.height > vh - 8) oy = vh - 8 - rect.height - y;
    setOffset({ x: ox, y: oy });
  }, [visible, x, y]);

  return (
    <AnimatePresence>
      {visible && (
        <motion.div
          ref={ref}
          initial={{ opacity: 0, y: y + 6, scale: 0.96 }}
          animate={{ opacity: 1, y: y + offset.y, scale: 1, x: x + offset.x }}
          exit={{ opacity: 0, y: y + 4, scale: 0.96 }}
          transition={{ duration: 0.15, ease: "easeOut" }}
          className="fixed z-[9999] bg-popover/95 backdrop-blur-md border border-border/50 rounded-xl shadow-2xl p-3 min-w-[140px] max-w-[240px] pointer-events-none"
        >
          {label && (
            <div className="flex items-center gap-1.5 mb-1">
              {color && (
                <span className="shrink-0 rounded-full" style={{ width: 8, height: 8, background: color }} />
              )}
              <p className="text-xs font-medium text-muted-foreground">{label}</p>
            </div>
          )}
          <p className="text-sm font-semibold tabular-nums">{value}</p>
          {subtitle && (
            <p className="text-[10px] text-muted-foreground mt-0.5">{subtitle}</p>
          )}
          {children}
        </motion.div>
      )}
    </AnimatePresence>
  );
}

export function useFloatingTooltip() {
  const [tooltip, setTooltip] = useState<{
    visible: boolean;
    x: number;
    y: number;
    label: string;
    value: string;
    color?: string;
    subtitle?: string;
  }>({ visible: false, x: 0, y: 0, label: "", value: "" });

  const show = useCallback((e: React.MouseEvent, data: { label: string; value: string; color?: string; subtitle?: string }) => {
    const rect = (e.currentTarget as HTMLElement).getBoundingClientRect();
    setTooltip({
      visible: true,
      x: rect.right,
      y: rect.top + rect.height / 2,
      label: data.label,
      value: data.value,
      color: data.color,
      subtitle: data.subtitle,
    });
  }, []);

  const hide = useCallback(() => {
    setTooltip((prev) => ({ ...prev, visible: false }));
  }, []);

  return { tooltip, show, hide };
}
