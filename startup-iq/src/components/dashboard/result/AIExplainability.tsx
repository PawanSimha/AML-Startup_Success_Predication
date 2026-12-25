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

import { motion } from "framer-motion";
import { TrendingUp, TrendingDown, Info } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { SectionHeading } from "@/components/dashboard/result/SectionHeading";
import { FloatingTooltip, useFloatingTooltip } from "@/components/shared/ChartTooltip";
import type { IntelligenceResponse } from "@/lib/types";

interface AIExplainabilityProps {
  shapValues: Record<string, number>;
  result: IntelligenceResponse;
}

function formatFeatureName(name: string): string {
  const words = name
    .replace(/_/g, " ")
    .replace(/\b\w/g, (c) => c.toUpperCase());
  return words.length > 26 ? words.slice(0, 26) + "…" : words;
}

export function AIExplainability({ shapValues, result }: AIExplainabilityProps) {
  const { tooltip, show, hide } = useFloatingTooltip();

  const entries = Object.entries(shapValues)
    .filter(([, v]) => v !== 0)
    .sort(([, a], [, b]) => Math.abs(b) - Math.abs(a))
    .slice(0, 8);

  const maxAbs = Math.max(...entries.map(([, v]) => Math.abs(v)), 0.001);

  return (
    <motion.section
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, ease: [0.25, 0.1, 0.25, 1] as [number, number, number, number] }}
    >
      <SectionHeading
        index="05 · Model Reasoning"
        title="What's Driving This Prediction"
        description="Feature-level contribution to the success probability, ranked by influence."
      />
      <Card>
        <CardContent className="p-6">
          {entries.length === 0 ? (
            <p className="text-sm text-muted-foreground">
              {result.explainable
                ? "No SHAP attribution available for this prediction."
                : "This model is not explainable — attribution is unavailable."}
            </p>
          ) : (
            <div className="space-y-4">
              {entries.map(([name, value], i) => {
                const positive = value >= 0;
                const pct = (Math.abs(value) / maxAbs) * 50;
                const color = positive ? "#10b981" : "#ef4444";
                return (
                  <div
                    key={name}
                    className="grid grid-cols-[minmax(0,1fr)_2.2rem] items-center gap-3"
                    onMouseMove={(e) =>
                      show(e, {
                        label: formatFeatureName(name),
                        value: `${value >= 0 ? "+" : ""}${value.toFixed(4)}`,
                        subtitle: positive
                          ? "Increases success probability"
                          : "Decreases success probability",
                        color,
                      })
                    }
                    onMouseLeave={hide}
                  >
                    <div className="min-w-0">
                      <p className="truncate text-[13px] font-medium text-foreground">
                        {formatFeatureName(name)}
                      </p>
                      <div className="relative mt-1.5 h-2 overflow-hidden rounded-full bg-muted">
                        <div className="absolute inset-y-0 left-1/2 w-px bg-foreground/20" />
                        <motion.div
                          className="absolute inset-y-0 rounded-full"
                          style={{ background: color }}
                          initial={positive ? { left: "50%", width: 0 } : { right: "50%", width: 0 }}
                          animate={positive ? { left: "50%", width: `${pct}%` } : { right: "50%", width: `${pct}%` }}
                          transition={{ duration: 0.7, ease: "easeOut", delay: i * 0.05 }}
                        />
                      </div>
                    </div>
                    <span
                      className="text-right font-mono text-[11px] font-semibold tabular-nums"
                      style={{ color }}
                    >
                      {value >= 0 ? "+" : ""}
                      {value.toFixed(3)}
                    </span>
                  </div>
                );
              })}
            </div>
          )}

          <div className="mt-6 flex flex-wrap items-center justify-between gap-3 border-t border-border/60 pt-4">
            <div className="flex flex-wrap items-center gap-4 text-[11px] text-muted-foreground">
              <span className="flex items-center gap-1.5">
                <TrendingUp className="h-3.5 w-3.5 text-emerald-500" />
                Increases probability
              </span>
              <span className="flex items-center gap-1.5">
                <TrendingDown className="h-3.5 w-3.5 text-red-500" />
                Decreases probability
              </span>
              <span className="hidden items-center gap-1.5 sm:flex">
                <Info className="h-3.5 w-3.5" />
                Hover a bar for exact impact
              </span>
            </div>
            <span className="font-mono text-[11px] text-muted-foreground">
              {entries.length} / {Object.keys(shapValues).length} features shown
            </span>
          </div>

          <FloatingTooltip
            visible={tooltip.visible}
            x={tooltip.x}
            y={tooltip.y}
            label={tooltip.label}
            value={tooltip.value}
            color={tooltip.color}
            subtitle={tooltip.subtitle}
          />
        </CardContent>
      </Card>
    </motion.section>
  );
}
