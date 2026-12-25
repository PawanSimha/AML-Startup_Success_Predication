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

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { PageSkeleton } from "@/components/shared/LoadingSkeleton";
import { BestModelCard } from "@/components/model/BestModelCard";
import { MetricsGrid } from "@/components/model/MetricsGrid";
import { ModelComparisonChart } from "@/components/charts/ModelComparisonChart";
import { ModelComparisonTable } from "@/components/model/ModelComparisonTable";
import { api } from "@/lib/api-client";
import type { AllModelsMetadata } from "@/lib/types";
import {
  ALL_MODELS,
  BEST_MODEL_NAME,
  BEST_METRICS,
  DEFAULT_DATASET_VERSION,
  DEFAULT_MODEL_VERSION,
  DEFAULT_TRAINING_DATE,
} from "@/lib/models-data";
import {
  BrainCircuit,
  FlaskConical,
  GitBranch,
  Layers,
  Server,
  SlidersHorizontal,
} from "lucide-react";

const protocol = [
  {
    icon: Layers,
    title: "Feature Pipeline",
    desc: "9 engineered features and 5-technique majority-vote selection produce a 15-feature model input matrix.",
  },
  {
    icon: SlidersHorizontal,
    title: "Model Search & HPO",
    desc: "6 model families benchmarked; top candidates tuned with Optuna and a RandomizedSearchCV fallback.",
  },
  {
    icon: GitBranch,
    title: "Validation Protocol",
    desc: "Stratified holdout evaluation plus 5-fold stratified cross-validation for reliable model comparison.",
  },
  {
    icon: FlaskConical,
    title: "Experiment Tracking",
    desc: "MLflow run tracking, filesystem model registry, and versioned artifacts with training metric manifests.",
  },
  {
    icon: BrainCircuit,
    title: "Explainability Routing",
    desc: "SHAP automatically selects TreeExplainer, LinearExplainer, or Kernel fallback based on model family.",
  },
  {
    icon: Server,
    title: "Production Serving",
    desc: "FastAPI inference with Pydantic validation, health/readiness probes, structured logs, and Docker packaging.",
  },
];

export default function ModelPage() {
  const [metadata, setMetadata] = useState<AllModelsMetadata | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        const [version, health] = await Promise.all([api.version(), api.health()]);
        setMetadata({
          models: ALL_MODELS,
          best_model: version.model_name,
          best_metrics: version.training_metrics,
          dataset_version: version.dataset_version,
          model_version: version.model_version,
          selection_primary_metric: "roc_auc",
          git_commit: version.git_commit,
          training_date: health.training_date,
        });
      } catch {
        setMetadata({
          models: ALL_MODELS,
          best_model: BEST_MODEL_NAME,
          best_metrics: BEST_METRICS,
          dataset_version: DEFAULT_DATASET_VERSION,
          model_version: DEFAULT_MODEL_VERSION,
          selection_primary_metric: "roc_auc",
          git_commit: "",
          training_date: DEFAULT_TRAINING_DATE,
        });
      }
      setLoading(false);
    }
    load();
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen px-4 py-8">
        <div className="container mx-auto max-w-6xl">
          <PageSkeleton />
        </div>
      </div>
    );
  }

  if (!metadata) {
    return (
      <div className="min-h-screen px-4 py-8">
        <div className="container mx-auto max-w-3xl text-center py-20">
          <h2 className="text-2xl font-bold">Unable to load model data</h2>
          <p className="text-muted-foreground mt-2">
            Make sure the API server is running.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen px-4 py-8">
      <div className="container mx-auto max-w-6xl">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <Badge variant="secondary" className="mb-4">
            ML System & Evaluation
          </Badge>
          <h1 className="text-3xl md:text-4xl font-bold tracking-tight">
            Model & Experimental Performance
          </h1>
          <p className="text-muted-foreground mt-2 max-w-xl">
            Benchmarking, hyperparameter tuning, validation, and explainability across all trained models.
          </p>
        </motion.div>

        <div className="space-y-8">
          <BestModelCard metadata={metadata} />
          <MetricsGrid metadata={metadata} />

          <div>
            <h2 className="text-xl font-semibold mb-4">Training & Evaluation Protocol</h2>
            <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {protocol.map((item) => (
                <Card key={item.title}>
                  <CardContent className="p-5">
                    <div className="flex items-start gap-3">
                      <div className="mt-0.5 h-8 w-8 rounded-lg bg-primary/10 flex items-center justify-center shrink-0">
                        <item.icon className="h-4 w-4 text-primary" />
                      </div>
                      <div>
                        <h3 className="font-semibold text-sm mb-1">{item.title}</h3>
                        <p className="text-xs text-muted-foreground leading-relaxed">
                          {item.desc}
                        </p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>

          <ModelComparisonChart models={metadata.models} />
          <div>
            <h2 className="text-xl font-semibold mb-4">All Models</h2>
            <ModelComparisonTable
              models={metadata.models}
              bestModel={metadata.best_model}
            />
          </div>
        </div>
      </div>
    </div>
  );
}
