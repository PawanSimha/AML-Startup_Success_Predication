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
import { Lightbulb } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { SectionHeading } from "@/components/dashboard/result/SectionHeading";
import { recommendationPriority } from "@/lib/result-analysis";
import type { IntelligenceResponse } from "@/lib/types";

interface RecommendationsSectionProps {
  result: IntelligenceResponse;
}

const PRIORITY_TONE: Record<string, string> = {
  High: "bg-red-500/10 text-red-600 ring-red-500/30 dark:text-red-400",
  Medium: "bg-amber-500/10 text-amber-600 ring-amber-500/30 dark:text-amber-400",
  Low: "bg-muted text-muted-foreground ring-border",
};

export function RecommendationsSection({ result }: RecommendationsSectionProps) {
  return (
    <motion.section
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, ease: [0.25, 0.1, 0.25, 1] as [number, number, number, number] }}
    >
      <SectionHeading
        index="07 · Action Plan"
        title="Recommendations"
        description="Prioritized next steps suggested by the model."
      />
      <Card>
        <CardContent className="space-y-3 p-5">
          {result.recommendations.length > 0 ? (
            result.recommendations.map((rec, i) => {
              const priority = recommendationPriority(i);
              return (
                <div
                  key={i}
                  className="flex items-start gap-3 rounded-xl border border-border/60 bg-background/50 p-3.5"
                >
                  <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-primary/10 font-mono text-sm font-semibold text-primary">
                    {i + 1}
                  </span>
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center justify-between gap-2">
                      <p className="text-sm font-medium text-foreground">{rec}</p>
                      <span
                        className={`inline-flex shrink-0 items-center rounded-full px-2 py-0.5 text-[10px] font-medium uppercase tracking-wider ring-1 ${PRIORITY_TONE[priority]}`}
                      >
                        {priority}
                      </span>
                    </div>
                    <p className="mt-1 text-xs text-muted-foreground">
                      {i === 0
                        ? "Highest-leverage action — address first."
                        : "Supporting action — schedule after high-priority items."}
                    </p>
                  </div>
                </div>
              );
            })
          ) : (
            <div className="flex items-center gap-3 p-3 text-sm text-muted-foreground">
              <Lightbulb className="h-4 w-4 text-amber-500" />
              No recommendations available.
            </div>
          )}
        </CardContent>
      </Card>
    </motion.section>
  );
}
