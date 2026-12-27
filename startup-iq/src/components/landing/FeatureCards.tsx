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
import {
  BrainCircuit,
  TrendingUp,
  Lightbulb,
  Globe,
  ArrowRight,
} from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { FloatingTooltip, useFloatingTooltip } from "@/components/shared/ChartTooltip";

const features = [
  {
    icon: BrainCircuit,
    title: "Explainable by Design",
    description: "SHAP attribution on every prediction — an auto-routed Tree, Linear, or Kernel explainer shows exactly which factors drive the outcome.",
  },
  {
    icon: TrendingUp,
    title: "Gradient Boosting",
    description: "XGBoost classifier served in production (0.8146 ROC-AUC) from a 6-family model benchmark; the training pipeline supports Optuna hyperparameter optimization and 5-fold CV.",
  },
  {
    icon: Lightbulb,
    title: "Robust Feature Pipeline",
    description: "9 engineered domain features and majority-vote selection across 5 techniques produce a compact 15-feature model input.",
  },
  {
    icon: Globe,
    title: "Production ML Serving",
    description: "Typed FastAPI inference with Pydantic validation, RFC 7807 errors, health/readiness probes, and containerized deployment.",
  },
];

const shapDemo = [
  { name: "Company age", value: 0.083, positive: true },
  { name: "Funding duration", value: 0.042, positive: true },
  { name: "Funding total (log)", value: 0.038, positive: true },
  { name: "Industry category", value: 0.031, positive: true },
  { name: "Time to first funding", value: -0.021, positive: false },
];

export function FeatureCards() {
  const { tooltip, show, hide } = useFloatingTooltip();
  return (
    <section className="py-16 px-4" id="features">
      <div className="container mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="text-center mb-10"
        >
          <Badge variant="secondary" className="mb-3">
            <BrainCircuit className="mr-1 h-3.5 w-3.5" />
            ML System Capabilities
          </Badge>
          <h2 className="text-3xl md:text-4xl font-bold tracking-tight">
            Engineered for the full ML lifecycle
          </h2>
          <p className="mt-3 text-muted-foreground max-w-xl mx-auto">
            Engineered for the full ML lifecycle — from feature pipeline to explainable inference.
          </p>
        </motion.div>

        <div className="grid lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 grid sm:grid-cols-2 gap-4">
            {features.map((feature, i) => (
              <motion.div
                key={feature.title}
                initial={{ opacity: 0, y: 16 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true, margin: "-50px" }}
                transition={{ delay: i * 0.06, duration: 0.35 }}
              >
                <Card className="group h-full transition-all duration-300 hover:shadow-md hover:-translate-y-0.5">
                  <CardContent className="p-5">
                    <div className="h-9 w-9 rounded-lg bg-primary/10 flex items-center justify-center mb-3 group-hover:bg-primary/20 transition-colors">
                      <feature.icon className="h-4.5 w-4.5 text-primary" />
                    </div>
                    <h3 className="font-semibold text-sm mb-1.5">{feature.title}</h3>
                    <p className="text-xs text-muted-foreground leading-relaxed">
                      {feature.description}
                    </p>
                  </CardContent>
                </Card>
              </motion.div>
            ))}
          </div>

          <motion.div
            initial={{ opacity: 0, x: 16 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.4 }}
          >
            <Card className="h-full">
              <CardContent className="p-5">
                <div className="flex items-center gap-2 mb-3">
                  <BrainCircuit className="h-4 w-4 text-primary" />
                  <h3 className="text-sm font-semibold">How predictions are explained</h3>
                </div>
                <p className="text-xs text-muted-foreground mb-4">
                  Local SHAP values decompose each prediction into per-feature contributions.
                </p>
                <div className="space-y-2.5">
                  {shapDemo.map((feat) => {
                    const maxVal = 0.083;
                    const width = (Math.abs(feat.value) / maxVal) * 100;
                    return (
                      <div
                        key={feat.name}
                        className="cursor-help"
                        onMouseEnter={(e) => show(e, { label: feat.name, value: `${feat.positive ? "+" : ""}${feat.value.toFixed(3)}`, color: feat.positive ? "#10b981" : "#ef4444", subtitle: feat.positive ? "Increases success probability" : "Decreases success probability" })}
                        onMouseLeave={hide}
                      >
                        <div className="flex justify-between text-xs mb-0.5">
                          <span className="text-muted-foreground">{feat.name}</span>
                          <span className={feat.positive ? "text-emerald-600 font-medium" : "text-red-500 font-medium"}>
                            {feat.positive ? "+" : ""}
                            {feat.value.toFixed(3)}
                          </span>
                        </div>
                        <div className="h-1.5 bg-muted rounded-full overflow-hidden flex">
                          <div
                            className={`h-full rounded-full ${feat.positive ? "bg-emerald-500 ml-auto" : "bg-red-500"}`}
                            style={{ width: `${Math.min(width, 100)}%` }}
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>
                <div className="flex items-center gap-1 mt-3 pt-2.5 border-t text-[10px] text-muted-foreground">
                  <ArrowRight className="h-3 w-3" />
                  <span>Try it on the dashboard</span>
                </div>
              </CardContent>
            </Card>
          </motion.div>
        </div>
      </div>
      <FloatingTooltip {...tooltip} />
    </section>
  );
}

