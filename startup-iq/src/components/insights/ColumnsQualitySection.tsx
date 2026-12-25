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


import { useState, Fragment } from "react";
import { Columns, ChevronDown, ChevronUp, Eraser } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { FloatingTooltip, useFloatingTooltip } from "@/components/shared/ChartTooltip";
import { SectionHeader } from "./SectionHeader";
import { COLUMNS } from "@/lib/insights-data";

const CLEANING_STEPS = [
  "Parsed funding_total_usd from text, replacing '-' with NaN",
  "Coerced date columns to datetime",
  "Imputed funding_total_usd (median $5.8M) and funding_rounds (mode 1)",
  "Ordinal-encoded categorical columns with unknown → -1",
  "Standard-scaled 15 numeric features",
  "Removed identifiers (permalink, name, homepage_url, city)",
];

function kindColor(kind: string) {
  switch (kind) {
    case "numeric": return "bg-blue-500/10 text-blue-600 border-blue-500/20";
    case "categorical": return "bg-violet-500/10 text-violet-600 border-violet-500/20";
    case "date": return "bg-amber-500/10 text-amber-600 border-amber-500/20";
    default: return "bg-zinc-500/10 text-zinc-600 border-zinc-500/20";
  }
}

export function ColumnsQualitySection() {
  const { tooltip, show, hide } = useFloatingTooltip();
  const [expanded, setExpanded] = useState<string | null>(null);
  const [showCleaning, setShowCleaning] = useState(false);

  const toggle = (name: string) => setExpanded(expanded === name ? null : name);

  return (
    <section id="columns" className="scroll-mt-20">
      <SectionHeader
        title="Columns & Data Quality"
        description="Every column with its type, completeness, and the cleaning pipeline applied."
        icon={<Columns className="h-5 w-5" />}
      />

      <div className="rounded-lg border border-border/60 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-xs">
            <thead>
              <tr className="bg-muted/50 border-b border-border/60">
                <th className="text-left p-2.5 font-medium text-muted-foreground">Column</th>
                <th className="text-left p-2.5 font-medium text-muted-foreground">Type</th>
                <th className="text-left p-2.5 font-medium text-muted-foreground">Dtype</th>
                <th className="text-right p-2.5 font-medium text-muted-foreground">Missing</th>
                <th className="text-right p-2.5 font-medium text-muted-foreground">Unique</th>
                <th className="text-left p-2.5 font-medium text-muted-foreground w-1/3">Example</th>
              </tr>
            </thead>
            <tbody>
              {COLUMNS.map((col) => (
                <Fragment key={col.name}>
                  <tr
                    className="border-b border-border/30 hover:bg-muted/30 cursor-pointer transition-colors"
                    onClick={() => toggle(col.name)}
                  >
                    <td className="p-2.5">
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-xs font-semibold break-all max-w-[120px]">{col.name}</span>
                      </div>
                    </td>
                    <td className="p-2.5">
                      <Badge variant="outline" className={`text-[10px] px-1.5 py-0 ${kindColor(col.kind)}`}>
                        {col.kind}
                      </Badge>
                    </td>
                    <td className="p-2.5 text-muted-foreground font-mono text-[10px]">{col.dtype}</td>
                    <td className="p-2.5 text-right">
                      <div className="flex items-center justify-end gap-2">
                        <div
                          className="w-16 h-1.5 bg-muted rounded-full overflow-hidden cursor-help"
                          onMouseEnter={(e) => show(e, { label: col.name, value: `${col.missingPct.toFixed(1)}% missing`, subtitle: `${col.missingPct === 0 ? "No missing values" : col.missingPct < 5 ? "Low missing rate" : col.missingPct < 15 ? "Moderate missing rate" : "High missing rate — inspect column"}` })}
                          onMouseLeave={hide}
                        >
                          <div
                            className={`h-full rounded-full ${
                              col.missingPct === 0 ? "bg-emerald-500" :
                              col.missingPct < 5 ? "bg-amber-500" :
                              col.missingPct < 15 ? "bg-orange-500" : "bg-red-500"
                            }`}
                            style={{ width: `${Math.min(col.missingPct * 4, 100)}%` }}
                          />
                        </div>
                        <span className={`text-[11px] w-10 text-right ${
                          col.missingPct === 0 ? "text-emerald-600" :
                          col.missingPct < 5 ? "text-amber-600" :
                          col.missingPct < 15 ? "text-orange-600" : "text-red-600"
                        }`}>
                          {col.missingPct.toFixed(1)}%
                        </span>
                      </div>
                    </td>
                    <td className="p-2.5 text-right text-muted-foreground">{col.unique.toLocaleString("en-US")}</td>
                    <td className="p-2.5 text-muted-foreground font-mono text-[10px] break-all max-w-[150px]">{col.example}</td>
                  </tr>
                  {expanded === col.name && (
                    <tr key={`${col.name}-detail`} className="bg-muted/20">
                      <td colSpan={6} className="p-3">
                        <div className="grid gap-3 md:grid-cols-2 text-xs">
                          <div>
                            <p className="text-muted-foreground mb-1">{col.description}</p>
                          </div>
                          <div className="flex flex-wrap gap-1.5">
                            {col.min !== undefined && (
                              <Badge variant="secondary" className="text-[10px] font-normal">
                                Min: {col.min.toLocaleString("en-US")}
                              </Badge>
                            )}
                            {col.max !== undefined && (
                              <Badge variant="secondary" className="text-[10px] font-normal">
                                Max: {col.max.toLocaleString("en-US")}
                              </Badge>
                            )}
                            {col.mean !== undefined && (
                              <Badge variant="secondary" className="text-[10px] font-normal">
                                Mean: {col.mean.toLocaleString("en-US")}
                              </Badge>
                            )}
                            {col.median !== undefined && (
                              <Badge variant="secondary" className="text-[10px] font-normal">
                                Median: {col.median.toLocaleString("en-US")}
                              </Badge>
                            )}
                            {col.topCategories && (
                              <div className="w-full mt-1">
                                <p className="text-[10px] text-muted-foreground mb-1">Top values:</p>
                                <div className="flex flex-wrap gap-1">
                                  {col.topCategories.map((c) => (
                                    <Badge key={c.name} variant="outline" className="text-[10px] font-normal">
                                      {c.name}: {c.count.toLocaleString("en-US")}
                                    </Badge>
                                  ))}
                                </div>
                              </div>
                            )}
                          </div>
                        </div>
                      </td>
                    </tr>
                  )}
                </Fragment>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <button
        onClick={() => setShowCleaning(!showCleaning)}
        className="mt-4 w-full flex items-center justify-center gap-1.5 p-2.5 rounded-lg border border-dashed border-border bg-muted/20 hover:bg-muted/40 transition-colors text-xs text-muted-foreground"
      >
        <Eraser className="h-3.5 w-3.5" />
        {showCleaning ? "Hide" : "Show"} data cleaning steps
        {showCleaning ? <ChevronUp className="h-3 w-3" /> : <ChevronDown className="h-3 w-3" />}
      </button>

      {showCleaning && (
        <div className="mt-3 rounded-lg border border-border/60 bg-card p-4">
          <ol className="space-y-1.5 text-xs text-muted-foreground">
            {CLEANING_STEPS.map((step, i) => (
              <li key={i} className="flex gap-2">
                <span className="text-primary font-mono shrink-0">{i + 1}.</span>
                <span>{step}</span>
              </li>
            ))}
          </ol>
        </div>
      )}
      <FloatingTooltip {...tooltip} />
    </section>
  );
}

