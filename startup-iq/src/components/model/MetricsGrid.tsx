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

import { Card, CardContent } from "@/components/ui/card";
import {
  BarChart3,
  Target,
  Activity,
  TrendingUp,
  Clock,
  Database,
} from "lucide-react";
import type { AllModelsMetadata } from "@/lib/types";

interface MetricsGridProps {
  metadata: AllModelsMetadata;
}

export function MetricsGrid({ metadata }: MetricsGridProps) {
  const best = metadata.best_metrics;

  const items = [
    {
      icon: BarChart3,
      label: "ROC-AUC",
      value: best.roc_auc.toFixed(4),
      desc: "Area Under Curve",
      color: "text-blue-500",
    },
    {
      icon: Target,
      label: "Accuracy",
      value: (best.accuracy * 100).toFixed(2) + "%",
      desc: "Correct predictions",
      color: "text-emerald-500",
    },
    {
      icon: Activity,
      label: "F1 Score",
      value: (best.f1 * 100).toFixed(2) + "%",
      desc: "Harmonic mean of precision & recall",
      color: "text-violet-500",
    },
    {
      icon: TrendingUp,
      label: "Primary Metric",
      value: metadata.selection_primary_metric.toUpperCase(),
      desc: "Model selection criterion",
      color: "text-amber-500",
    },
    {
      icon: Clock,
      label: "Training Date",
      value: metadata.training_date,
      desc: "Last training run",
      color: "text-rose-500",
    },
    {
      icon: Database,
      label: "Dataset",
      value: metadata.dataset_version,
      desc: "Training data version",
      color: "text-cyan-500",
    },
  ];

  return (
    <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
      {items.map((item) => (
        <Card key={item.label}>
          <CardContent className="p-5">
            <div className="flex items-start gap-3">
              <div className={`mt-0.5 ${item.color}`}>
                <item.icon className="h-5 w-5" />
              </div>
              <div>
                <div className="text-xs text-muted-foreground">{item.label}</div>
                <div className="text-lg font-semibold mt-0.5">{item.value}</div>
                <div className="text-xs text-muted-foreground mt-0.5">{item.desc}</div>
              </div>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
