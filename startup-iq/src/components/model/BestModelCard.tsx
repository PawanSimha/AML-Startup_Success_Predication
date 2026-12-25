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
import { TrendingUp, Award, Cpu } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import type { AllModelsMetadata } from "@/lib/types";

interface BestModelCardProps {
  metadata: AllModelsMetadata;
}

export function BestModelCard({ metadata }: BestModelCardProps) {
  const best = metadata.best_metrics;

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
    >
      <Card className="relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-br from-blue-50/50 via-transparent to-emerald-50/30 dark:from-blue-950/20 dark:to-emerald-950/10" />
        <CardContent className="relative p-8">
          <div className="flex items-start justify-between mb-6">
            <div>
              <Badge className="mb-2">
                <Award className="mr-1 h-3.5 w-3.5" />
                Best Model
              </Badge>
              <h2 className="text-2xl font-bold flex items-center gap-2">
                <Cpu className="h-6 w-6 text-primary" />
                {metadata.best_model}
              </h2>
              <p className="text-sm text-muted-foreground mt-1">
                Version {metadata.model_version} &middot; Trained{" "}
                {metadata.training_date}
              </p>
            </div>
            <div className="hidden sm:block">
              <TrendingUp className="h-12 w-12 text-emerald-500/20" />
            </div>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
            {[
              { label: "ROC-AUC", value: (best.roc_auc * 100).toFixed(1), suffix: "%" },
              { label: "Accuracy", value: (best.accuracy * 100).toFixed(1), suffix: "%" },
              { label: "F1 Score", value: (best.f1 * 100).toFixed(1), suffix: "%" },
              { label: "Selection", value: "ROC-AUC", suffix: "" },
            ].map((metric) => (
              <div key={metric.label}>
                <div className="text-xs text-muted-foreground">{metric.label}</div>
                <div className="text-2xl font-bold mt-1">
                  {metric.value}
                  <span className="text-sm font-normal text-muted-foreground ml-0.5">
                    {metric.suffix}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </motion.div>
  );
}
