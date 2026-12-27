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
import Link from "next/link";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import {
  ArrowRight,
  CheckCircle2,
  BrainCircuit,
  ShieldCheck,
  BarChart3,
  Lightbulb,
  Globe,
  Zap,
  Layers,
  SlidersHorizontal,
  GitBranch,
} from "lucide-react";

const features = [
  {
    icon: BrainCircuit,
    title: "SHAP Explainability",
    desc: "Every prediction ships with exact per-feature attribution from an auto-selected Tree, Linear, or Kernel SHAP explainer.",
    details: [
      "Per-feature impact analysis",
      "Center-axis SHAP attribution panel",
      "Top positive & negative factors",
    ],
  },
  {
    icon: BarChart3,
    title: "Multi-Model Benchmarking",
    desc: "Six model families were trained and compared head-to-head before selecting the production model.",
    details: [
      "Logistic Regression → CatBoost",
      "ROC-AUC, F1, accuracy, PR-AUC & log loss",
      "XGBoost production model at 0.8146 ROC-AUC",
    ],
  },
  {
    icon: SlidersHorizontal,
    title: "Hyperparameter Optimization",
    desc: "Optuna-driven search maximizes cross-validated ROC-AUC, with a RandomizedSearchCV fallback for reproducible tuning.",
    details: [
      "Optuna + RandomizedSearchCV fallback",
      "5-fold stratified cross-validation",
      "Top-2 candidate tuning configuration",
    ],
  },
  {
    icon: Layers,
    title: "Feature Engineering & Selection",
    desc: "Raw funding and timeline fields are transformed into a compact model matrix with domain-driven feature engineering.",
    details: [
      "9 engineered features from dates & funding",
      "5 selection techniques + majority vote",
      "15-feature model input matrix",
    ],
  },
  {
    icon: GitBranch,
    title: "Experiment Tracking & Registry",
    desc: "Training runs are tracked with MLflow and every trained artifact is versioned in the model registry.",
    details: [
      "MLflow experiment tracking",
      "9 versioned model artifacts",
      "Metadata + metric manifests",
    ],
  },
  {
    icon: Lightbulb,
    title: "Intelligence Layer",
    desc: "Model probabilities are converted into health scores, risk scores, factor summaries, and tailored recommendations.",
    details: [
      "Health & investor risk scoring",
      "Industry & funding benchmarks",
      "Priority-tagged recommendations",
    ],
  },
  {
    icon: Zap,
    title: "Production Inference API",
    desc: "A typed FastAPI service exposes low-latency predictions and SHAP explanations with strict request validation.",
    details: [
      "~117ms average inference",
      "Pydantic v2 + ISO 3166-1 validation",
      "RFC 7807 Problem Details errors",
    ],
  },
  {
    icon: ShieldCheck,
    title: "MLOps Health Probes",
    desc: "Container-ready serving with liveness and readiness checks, model metadata, and request-level observability.",
    details: [
      "Liveness & readiness endpoints",
      "Model version + training metrics",
      "Structured JSON logs with request IDs",
    ],
  },
  {
    icon: Globe,
    title: "Global Input Validity",
    desc: "Worldwide input coverage with standards-based validation for country codes and date ordering.",
    details: [
      "249 ISO 3166-1 Alpha-3 country codes",
      "Legacy code auto-mapping",
      "Date format & ordering checks",
    ],
  },
];

export default function FeaturesPage() {
  return (
    <div className="min-h-screen px-4 py-12">
      <div className="container mx-auto max-w-6xl">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center mb-12"
        >
          <Badge variant="secondary" className="mb-4">
            ML System Features
          </Badge>
          <h1 className="text-4xl md:text-5xl font-bold tracking-tight">
            Advanced ML across the full lifecycle
          </h1>
          <p className="mt-4 text-muted-foreground max-w-2xl mx-auto">
            From feature engineering and model tuning to explainable inference
            and MLOps, StartupIQ is engineered as an end-to-end machine learning system.
          </p>
        </motion.div>

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map((feature, i) => (
            <motion.div
              key={feature.title}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.05 }}
            >
              <Card className="h-full group hover:shadow-lg transition-all duration-300">
                <CardContent className="p-6">
                  <div className="h-10 w-10 rounded-lg bg-primary/10 flex items-center justify-center mb-4 group-hover:bg-primary/20 transition-colors">
                    <feature.icon className="h-5 w-5 text-primary" />
                  </div>
                  <h3 className="font-semibold mb-2">{feature.title}</h3>
                  <p className="text-sm text-muted-foreground leading-relaxed mb-4">
                    {feature.desc}
                  </p>
                  <ul className="space-y-1.5">
                    {feature.details.map((detail) => (
                      <li
                        key={detail}
                        className="flex items-center gap-2 text-xs text-muted-foreground"
                      >
                        <CheckCircle2 className="h-3.5 w-3.5 text-emerald-500 shrink-0" />
                        {detail}
                      </li>
                    ))}
                  </ul>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>

        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5 }}
          className="mt-12 text-center"
        >
          <Link
            href="/dashboard"
            className="inline-flex items-center justify-center rounded-lg bg-primary text-primary-foreground hover:bg-primary/80 h-9 gap-1.5 px-2.5 text-sm font-medium whitespace-nowrap transition-all"
          >
            Try It Now
            <ArrowRight className="ml-2 h-4 w-4" />
          </Link>
        </motion.div>
      </div>
    </div>
  );
}
