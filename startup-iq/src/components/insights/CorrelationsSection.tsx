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


import { Grid3x3 } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { FloatingTooltip, useFloatingTooltip } from "@/components/shared/ChartTooltip";
import { SectionHeader } from "./SectionHeader";
import { CORRELATION_MATRIX } from "@/lib/insights-data";

const FEATURES = ["funding_total_log", "funding_rounds", "company_age_years", "avg_funding_per_round", "funding_duration_days", "country_code"];

function corrBg(v: number) {
  if (v > 0) return `hsla(0, 75%, 55%, ${Math.min(1, 0.15 + v * 0.85)})`;
  return `hsla(215, 75%, 55%, ${Math.min(1, 0.15 + Math.abs(v) * 0.85)})`;
}

const pairs = [
  { a: "company_age_years", b: "funding_duration_days", v: 0.65 },
  { a: "funding_total_log", b: "funding_rounds", v: 0.59 },
  { a: "funding_total_log", b: "avg_funding_per_round", v: 0.46 },
  { a: "funding_rounds", b: "funding_duration_days", v: 0.42 },
  { a: "funding_total_log", b: "funding_duration_days", v: 0.31 },
  { a: "funding_rounds", b: "company_age_years", v: 0.28 },
];

export function CorrelationsSection() {
  const { tooltip, show, hide } = useFloatingTooltip();

  const strengthLabel = (v: number) => {
    const abs = Math.abs(v);
    if (abs >= 0.5) return "Strong";
    if (abs >= 0.3) return "Moderate";
    return "Weak";
  };

  return (
    <section id="correlation" className="scroll-mt-20">
      <SectionHeader
        title="Correlations"
        description="Pearson correlation between engineered numeric features."
        icon={<Grid3x3 className="h-5 w-5" />}
      />

      <div className="grid md:grid-cols-2 gap-4">
        <Card>
          <CardContent className="p-4">
            <p className="text-xs font-medium mb-3">Correlation Heatmap</p>
            <div className="overflow-x-auto">
              <table className="w-full border-collapse text-[10px]">
                <thead>
                  <tr>
                    <th className="p-1 text-left"></th>
                    {FEATURES.map((f) => (
                      <th key={f} className="p-1 font-medium text-muted-foreground whitespace-nowrap">
                        {f.replace(/_/g, " ").slice(0, 10)}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {CORRELATION_MATRIX.filter((r) => FEATURES.includes(r.feature)).map((row) => (
                    <tr key={row.feature}>
                      <td className="p-1 font-medium whitespace-nowrap text-muted-foreground">
                        {row.feature.replace(/_/g, " ")}
                      </td>
                      {FEATURES.map((f) => {
                        const v = (row as unknown as Record<string, number>)[f];
                        return (
                          <td
                            key={f}
                            className="p-1 text-center font-mono rounded cursor-help"
                            style={{ background: corrBg(v) }}
                            onMouseEnter={(e) => show(e, { label: `${row.feature.replace(/_/g, " ")} × ${f.replace(/_/g, " ")}`, value: v.toFixed(2), subtitle: `${strengthLabel(v)} ${v >= 0 ? "positive" : "negative"}` })}
                            onMouseLeave={hide}
                          >
                            {v.toFixed(2)}
                          </td>
                        );
                      })}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-xs font-medium mb-3">Strongest Feature Pairs</p>
            <div className="space-y-1.5">
              {pairs.map((p, i) => (
                <div key={i} className="flex items-center justify-between rounded-lg bg-muted/40 px-3 py-2 text-xs">
                  <span className="font-mono text-[10px]">
                    {p.a.replace(/_/g, " ")} ↔ {p.b.replace(/_/g, " ")}
                  </span>
                  <Badge variant={p.v > 0.4 ? "default" : "secondary"} className="font-mono text-[10px]">
                    {p.v.toFixed(2)}
                  </Badge>
                </div>
              ))}
            </div>
            <p className="mt-3 text-[11px] text-muted-foreground">
              Blue = positive correlation, Red = negative. Values range from -1 to +1.
            </p>
          </CardContent>
        </Card>
      </div>
      <FloatingTooltip {...tooltip} />
    </section>
  );
}

