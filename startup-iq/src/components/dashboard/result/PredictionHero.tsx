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
import { TrendingUp, TrendingDown, Sparkles, ShieldCheck, ShieldAlert } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { scoreColor } from "@/lib/result-analysis";
import type { IntelligenceResponse } from "@/lib/types";

interface PredictionHeroProps {
  result: IntelligenceResponse;
  timestamp?: number;
}

export function PredictionHero({ result, timestamp }: PredictionHeroProps) {
  const successful = result.predicted_outcome === "Likely Successful";
  const prob = Math.round(result.success_probability);
  const probColor = scoreColor(result.success_probability);
  const VerdictIcon = successful ? TrendingUp : TrendingDown;
  const GuardIcon = successful ? ShieldCheck : ShieldAlert;

  const confidenceTone =
    result.confidence === "High"
      ? "border-emerald-500/40 bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
      : result.confidence === "Medium"
        ? "border-amber-500/40 bg-amber-500/10 text-amber-600 dark:text-amber-400"
        : "border-red-500/40 bg-red-500/10 text-red-600 dark:text-red-400";

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.45, ease: [0.25, 0.1, 0.25, 1] as [number, number, number, number] }}
      className="relative overflow-hidden rounded-2xl border border-border bg-card"
    >
      <div
        className="pointer-events-none absolute -right-24 -top-24 h-64 w-64 rounded-full opacity-40 blur-3xl"
        style={{ background: successful ? "#10b981" : "#f59e0b" }}
      />
      <div className="relative flex flex-col gap-8 p-6 sm:p-8 lg:flex-row lg:items-center lg:justify-between">
        <div className="min-w-0">
          <div className="flex items-center gap-2 font-mono text-[11px] uppercase tracking-[0.2em] text-muted-foreground">
            <Sparkles className="h-3.5 w-3.5" />
            AI Verdict
          </div>
          <h2 className="mt-3 text-3xl font-semibold tracking-tight sm:text-4xl">
            {result.predicted_outcome}
          </h2>
          <div className="mt-4 flex flex-wrap items-center gap-2">
            <Badge className={confidenceTone}>{result.confidence} confidence</Badge>
            <Badge variant="secondary">
              <GuardIcon className="mr-1 h-3 w-3" />
              {result.explainable ? "Explainable" : "Black-box"}
            </Badge>
          </div>
          <p className="mt-4 text-xs text-muted-foreground">
            <span className="font-medium text-foreground">Model:</span>{" "}
            <span className="font-mono">{result.model_name}</span>
            {timestamp && (
              <>
                {" · "}
                <span className="font-mono">
                  {new Date(timestamp).toLocaleString("en-US")}
                </span>
              </>
            )}
          </p>
        </div>

        <div className="flex items-center gap-5 lg:flex-col lg:items-end lg:gap-3">
          <div className="text-right">
            <div
              className="flex items-baseline gap-1 font-mono font-semibold tabular-nums"
              style={{ fontSize: 44, lineHeight: 1, color: probColor }}
            >
              {prob}
              <span className="text-xl">%</span>
            </div>
            <p className="mt-2 text-xs uppercase tracking-[0.18em] text-muted-foreground">
              Success probability
            </p>
          </div>
          <div className="h-2 w-40 overflow-hidden rounded-full bg-muted">
            <motion.div
              initial={{ width: 0 }}
              animate={{ width: `${Math.max(prob, 2)}%` }}
              transition={{ duration: 0.9, ease: "easeOut", delay: 0.2 }}
              className="h-full rounded-full"
              style={{ background: probColor }}
            />
          </div>
        </div>

        <VerdictIcon
          className="pointer-events-none absolute bottom-3 right-3 h-16 w-16 opacity-10"
          style={{ color: successful ? "#10b981" : "#f59e0b" }}
        />
      </div>
    </motion.div>
  );
}
