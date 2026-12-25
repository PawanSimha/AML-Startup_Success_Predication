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
import { Database, Workflow, Cpu, BrainCircuit, BarChart3, Globe } from "lucide-react";

const steps = [
  { icon: Database, label: "Data Ingestion", desc: "66K+ Crunchbase-style records" },
  { icon: Workflow, label: "Feature Pipeline", desc: "9 engineered + majority-vote selection" },
  { icon: Cpu, label: "Model Search & HPO", desc: "6 families · Optuna-tuned XGBoost" },
  { icon: BrainCircuit, label: "SHAP Explainer", desc: "Tree / Linear / Kernel routing" },
  { icon: BarChart3, label: "Scoring Engine", desc: "Health, risk & benchmarks" },
  { icon: Globe, label: "ML Serving", desc: "Typed FastAPI + MLOps probes" },
];

export function HowItWorks() {
  return (
    <section className="py-16 px-4 bg-muted/30">
      <div className="container mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="text-center mb-10"
        >
          <h2 className="text-3xl md:text-4xl font-bold tracking-tight">How the ML pipeline works</h2>
          <p className="mt-3 text-muted-foreground max-w-xl mx-auto">
            From raw startup records to explainable model inference in six stages.
          </p>
        </motion.div>

        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3 max-w-4xl mx-auto">
          {steps.map((step, i) => (
            <motion.div
              key={step.label}
              initial={{ opacity: 0, y: 16 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-50px" }}
              transition={{ delay: i * 0.06 }}
              className="relative flex flex-col items-center text-center p-3"
            >
              {i < steps.length - 1 && (
                <div className="hidden lg:block absolute top-6 left-[55%] w-[45%] h-px border-t border-dashed border-border" />
              )}
              <div className="h-12 w-12 rounded-xl bg-primary/10 flex items-center justify-center mb-2">
                <step.icon className="h-5 w-5 text-primary" />
              </div>
              <h3 className="text-xs font-semibold mb-0.5">{step.label}</h3>
              <p className="text-[11px] text-muted-foreground leading-tight">{step.desc}</p>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}

