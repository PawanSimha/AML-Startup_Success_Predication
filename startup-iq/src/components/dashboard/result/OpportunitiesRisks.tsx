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
import { Sun, CloudRain, TrendingUp, TrendingDown } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { SectionHeading } from "@/components/dashboard/result/SectionHeading";
import { classifyFactor, impactByIndex } from "@/lib/result-analysis";
import type { IntelligenceResponse } from "@/lib/types";

interface OpportunitiesRisksProps {
  result: IntelligenceResponse;
}

function ImpactChip({ level }: { level: "High" | "Medium" | "Low" }) {
  const tone =
    level === "High"
      ? "bg-emerald-500/10 text-emerald-600 ring-emerald-500/30 dark:text-emerald-400"
      : level === "Medium"
        ? "bg-amber-500/10 text-amber-600 ring-amber-500/30 dark:text-amber-400"
        : "bg-muted text-muted-foreground ring-border";
  return (
    <span
      className={`inline-flex items-center rounded-full px-2 py-0.5 text-[10px] font-medium uppercase tracking-wider ring-1 ${tone}`}
    >
      {level}
    </span>
  );
}

function FactorRow({
  text,
  index,
  positive,
}: {
  text: string;
  index: number;
  positive: boolean;
}) {
  const { icon: Icon, tag, context } = classifyFactor(text);
  const level = impactByIndex(index);
  const accent = positive ? "text-emerald-500" : "text-red-500";

  return (
    <div className="flex items-start gap-3 rounded-xl border border-border/60 bg-background/50 p-3.5">
      <span
        className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-lg ring-1 ${
          positive
            ? "bg-emerald-500/10 text-emerald-500 ring-emerald-500/20"
            : "bg-red-500/10 text-red-500 ring-red-500/20"
        }`}
      >
        <Icon className="h-4 w-4" />
      </span>
      <div className="min-w-0 flex-1">
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-[11px] font-semibold uppercase tracking-wider text-muted-foreground">
            {tag}
          </span>
          <ImpactChip level={level} />
        </div>
        <p className="mt-1 text-sm leading-snug text-foreground">{text}</p>
        <p className="mt-1 flex items-center gap-1 text-xs text-muted-foreground">
          {positive ? (
            <TrendingUp className={`h-3 w-3 ${accent}`} />
          ) : (
            <TrendingDown className={`h-3 w-3 ${accent}`} />
          )}
          {context}
        </p>
      </div>
    </div>
  );
}

export function OpportunitiesRisks({ result }: OpportunitiesRisksProps) {
  return (
    <motion.section
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, ease: [0.25, 0.1, 0.25, 1] as [number, number, number, number] }}
    >
      <SectionHeading
        index="06 · Tailwinds & Headwinds"
        title="Opportunities and Risks"
        description="What is helping, and what is working against this venture."
      />
      <div className="grid gap-4 lg:grid-cols-2">
        <Card className="border-emerald-500/20">
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center gap-2 text-sm font-semibold">
              <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-emerald-500/10">
                <Sun className="h-4 w-4 text-emerald-500" />
              </span>
              Opportunities
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {result.top_positive_factors.length > 0 ? (
              result.top_positive_factors.map((f, i) => (
                <FactorRow key={i} text={f} index={i} positive />
              ))
            ) : (
              <p className="text-sm text-muted-foreground">No strong positive signals.</p>
            )}
          </CardContent>
        </Card>

        <Card className="border-red-500/20">
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center gap-2 text-sm font-semibold">
              <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-red-500/10">
                <CloudRain className="h-4 w-4 text-red-500" />
              </span>
              Risks
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {result.top_risk_factors.length > 0 ? (
              result.top_risk_factors.map((f, i) => (
                <FactorRow key={i} text={f} index={i} positive={false} />
              ))
            ) : (
              <p className="text-sm text-muted-foreground">No significant risk factors.</p>
            )}
          </CardContent>
        </Card>
      </div>
    </motion.section>
  );
}
