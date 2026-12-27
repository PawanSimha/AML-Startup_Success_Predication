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

import {
  ResponsiveContainer, BarChart, Bar, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip,
} from "recharts";
import { Target, GitBranch } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { ChartTooltip } from "@/components/shared/ChartTooltip";
import { SectionHeader } from "./SectionHeader";
import {
  TARGET_DISTRIBUTION, FEATURE_IMPORTANCE, FEATURE_ENGINEERING,
} from "@/lib/insights-data";

const PALETTE = [
  "hsl(221 83% 53%)", "hsl(262 83% 58%)", "hsl(291 64% 58%)",
  "hsl(330 81% 60%)", "hsl(12 76% 61%)", "hsl(38 92% 50%)",
  "hsl(142 71% 45%)", "hsl(199 89% 48%)",
];


const topImportance = FEATURE_IMPORTANCE.slice().sort((a, b) => b.treeImportance - a.treeImportance).slice(0, 8);

export function FeaturesTargetSection() {
  return (
    <section id="target" className="scroll-mt-20">
      <SectionHeader
        title="Target & Feature Importance"
        description="Target distribution, top predictive features, and the engineering pipeline."
        icon={<Target className="h-5 w-5" />}
      />

      <div className="grid md:grid-cols-2 gap-4 mb-4">
        <Card>
          <CardContent className="p-4">
            <p className="text-xs font-medium mb-3">Target Distribution</p>
            <div className="h-[220px] flex items-center justify-center">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={TARGET_DISTRIBUTION} dataKey="value" nameKey="name"
                    outerRadius={75} innerRadius={40} paddingAngle={2}
                  >
                    {TARGET_DISTRIBUTION.map((_, i) => (
                      <Cell key={i} fill={PALETTE[i % PALETTE.length]} />
                    ))}
                  </Pie>
                  <Tooltip content={<ChartTooltip />} />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <p className="text-[11px] text-muted-foreground text-center">
              Model target (13,334 rows): success 7,096 (acquired + ipo) vs failure 6,238 (closed). Operating rows dropped.
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <p className="text-xs font-medium mb-3">Feature Importance (Tree-based)</p>
            <div className="h-[220px]">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={topImportance.map((f) => ({ name: f.feature.replace(/_/g, " "), value: f.treeImportance }))}
                  layout="vertical" margin={{ left: 85, right: 10 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" horizontal={false} />
                  <XAxis type="number" tick={{ fontSize: 10 }} domain={[0, "dataMax"]} />
                  <YAxis type="category" dataKey="name" tick={{ fontSize: 9 }} width={80} />
                  <Tooltip content={<ChartTooltip formatter="percent" />} />
                  <Bar dataKey="value" radius={[0, 4, 4, 0]}>
                    {topImportance.map((_, i) => (
                      <Cell key={i} fill={PALETTE[i % PALETTE.length]} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardContent className="p-4">
          <div className="flex items-center gap-2 mb-3">
            <GitBranch className="h-4 w-4 text-primary" />
            <p className="text-xs font-medium">Feature Engineering</p>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-[11px]">
              <thead>
                <tr className="border-b border-border/60">
                  <th className="text-left p-2 font-medium text-muted-foreground">Engineered Feature</th>
                  <th className="text-left p-2 font-medium text-muted-foreground">Derived From</th>
                  <th className="text-left p-2 font-medium text-muted-foreground hidden sm:table-cell">Purpose</th>
                </tr>
              </thead>
              <tbody>
                {FEATURE_ENGINEERING.map((f) => (
                  <tr key={f.engineered} className="border-b border-border/30 last:border-0">
                    <td className="p-2 font-mono text-[10px] font-semibold whitespace-nowrap">{f.engineered}</td>
                    <td className="p-2 text-muted-foreground text-[10px]">{f.original}</td>
                    <td className="p-2 text-muted-foreground text-[10px] hidden sm:table-cell leading-snug">{f.why}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>
    </section>
  );
}

