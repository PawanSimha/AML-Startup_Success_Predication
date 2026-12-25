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
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { ChartTooltip } from "@/components/shared/ChartTooltip";
import type { ModelInfo } from "@/lib/types";

interface ModelComparisonChartProps {
  models: ModelInfo[];
}

export function ModelComparisonChart({ models }: ModelComparisonChartProps) {
  const data = models.map((m) => ({
    name: m.display,
    "ROC-AUC": Number((m.metrics.roc_auc * 100).toFixed(1)),
    F1: Number((m.metrics.f1 * 100).toFixed(1)),
    Accuracy: Number((m.metrics.accuracy * 100).toFixed(1)),
  }));

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-lg">Model Performance Comparison</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="h-[350px]">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data} barGap={4}>
              <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
              <XAxis
                dataKey="name"
                tick={{ fontSize: 11 }}
                interval={0}
                angle={-20}
                textAnchor="end"
                height={60}
              />
              <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
              <Tooltip content={<ChartTooltip formatter="percent" />} />
              <Legend wrapperStyle={{ fontSize: "12px", paddingTop: "8px" }} />
              <Bar dataKey="ROC-AUC" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              <Bar dataKey="F1" fill="#10b981" radius={[4, 4, 0, 0]} />
              <Bar dataKey="Accuracy" fill="#f59e0b" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </CardContent>
    </Card>
  );
}
