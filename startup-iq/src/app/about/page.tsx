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
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import {
  Database,
  GitBranch,
  BarChart3,
  Rocket,
  Cpu,
  Activity,
} from "lucide-react";

const milestones = [
  {
    icon: Database,
    year: "Phase 1",
    title: "ML Data & Feature Pipeline",
    desc: "Processed 66K+ startup records with reproducible preprocessing, 9 engineered features, and a 5-technique majority-vote feature selection stage producing a 15-feature model matrix.",
  },
  {
    icon: GitBranch,
    year: "Phase 2",
    title: "Model Search & Hyperparameter Optimization",
    desc: "Benchmarked 6 model families (Logistic Regression, Decision Tree, Random Forest, XGBoost, LightGBM, CatBoost) and tuned top candidates with Optuna over 5-fold stratified cross-validation.",
  },
  {
    icon: BarChart3,
    year: "Phase 3",
    title: "Evaluation & Explainability",
    desc: "Selected tuned XGBoost (ROC-AUC 0.8335, 76.78% accuracy), tracked experiments with MLflow, and integrated auto-routed SHAP Tree/Linear/Kernel explainers.",
  },
  {
    icon: Cpu,
    year: "Phase 4",
    title: "ML Inference Service",
    desc: "Built a typed FastAPI inference service with Pydantic validation, ISO 3166-1 checks, RFC 7807 errors, and structured JSON logging.",
  },
  {
    icon: Activity,
    year: "Phase 5",
    title: "MLOps & Production Readiness",
    desc: "Added a versioned model registry, health/readiness probes, Docker deployment, and a 63-test validation suite for reproducible model serving.",
  },
  {
    icon: Rocket,
    year: "Phase 6",
    title: "Interactive ML Product",
    desc: "Built this Next.js interface to expose model comparisons, SHAP attributions, prediction history, and pipeline diagnostics.",
  },
];

export default function AboutPage() {
  return (
    <div className="min-h-screen px-4 py-12">
      <div className="container mx-auto max-w-4xl">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-12"
        >
          <Badge variant="secondary" className="mb-4">
            About the Project
          </Badge>
          <h1 className="text-4xl md:text-5xl font-bold tracking-tight mb-4">
            StartupIQ
          </h1>
          <p className="text-lg text-muted-foreground max-w-2xl leading-relaxed">
            StartupIQ is a production-grade advanced machine learning system that
            predicts startup success probability from historical outcomes. Built
            around a full ML lifecycle - feature engineering, multi-model
            benchmarking, hyperparameter optimization, cross-validation, and
            MLOps - it combines rigorous model engineering with explainable AI
            to deliver transparent, actionable intelligence.
          </p>
        </motion.div>

        <div className="grid md:grid-cols-2 gap-6 mb-12">
          <Card>
            <CardContent className="p-6">
              <h3 className="font-semibold mb-2">The Problem</h3>
              <p className="text-sm text-muted-foreground leading-relaxed">
                Venture capital and startup evaluation traditionally relies on
                intuition and heuristics. StartupIQ provides a systematic,
                model-driven alternative, using an advanced machine learning
                pipeline to quantify outcomes from historical startup data.
              </p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-6">
              <h3 className="font-semibold mb-2">The Solution</h3>
              <p className="text-sm text-muted-foreground leading-relaxed">
                An end-to-end ML system that engineers predictive features,
                benchmarks 6 model families, optimizes hyperparameters with
                Optuna, selects a tuned XGBoost classifier (0.8335 ROC-AUC),
                explains predictions with SHAP, and serves them via a
                production-grade FastAPI inference service.
              </p>
            </CardContent>
          </Card>
        </div>

        <h2 className="text-2xl font-bold tracking-tight mb-6">ML Development Lifecycle</h2>
        <div className="space-y-6">
          {milestones.map((m, i) => (
            <motion.div
              key={m.title}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.1 }}
              className="relative pl-10 md:pl-16"
            >
              <div className="absolute left-0 top-1 h-8 w-8 rounded-full bg-primary/10 border border-primary/20 flex items-center justify-center">
                <m.icon className="h-4 w-4 text-primary" />
              </div>
              <div>
                <span className="text-xs font-medium text-muted-foreground">{m.year}</span>
                <h3 className="font-semibold">{m.title}</h3>
                <p className="text-sm text-muted-foreground">{m.desc}</p>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </div>
  );
}
