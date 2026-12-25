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


import Link from "next/link";
import { motion } from "framer-motion";
import { ArrowRight, Sparkles, BarChart3, Shield } from "lucide-react";
import { AnimatedCounter } from "@/components/shared/AnimatedCounter";

const stats = [
  { label: "Accuracy", value: 76.78, decimals: 2, suffix: "%" },
  { label: "ROC-AUC", value: 0.8335, decimals: 4, prefix: "" },
  { label: "Model Families", value: 6, decimals: 0 },
  { label: "Startups", value: 13334, decimals: 0, suffix: "+" },
];

export function HeroSection() {
  return (
    <section className="relative overflow-hidden px-4 pt-12 pb-16 md:pt-16 md:pb-24">
      <div className="absolute inset-0 bg-gradient-to-b from-blue-50/40 via-transparent to-transparent dark:from-blue-950/20" />
      <div className="absolute top-0 right-0 w-[600px] h-[600px] bg-gradient-to-bl from-blue-100/30 to-transparent rounded-full blur-3xl dark:from-blue-900/20" />
      <div className="absolute bottom-0 left-0 w-[400px] h-[400px] bg-gradient-to-tr from-emerald-100/20 to-transparent rounded-full blur-3xl dark:from-emerald-900/10" />

      <div className="container mx-auto relative">
        <div className="max-w-4xl mx-auto text-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
          >
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full border border-blue-200 bg-blue-50 text-blue-700 text-xs font-medium mb-6 dark:border-blue-800 dark:bg-blue-950 dark:text-blue-300">
              <Sparkles className="h-3.5 w-3.5" />
              Production ML System · XGBoost + SHAP
            </div>
          </motion.div>

          <motion.h1
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.1 }}
            className="text-4xl sm:text-5xl md:text-6xl lg:text-7xl font-bold tracking-tight leading-[1.1]"
          >
            Predict Startup{" "}
            <span className="bg-gradient-to-r from-blue-600 to-emerald-500 bg-clip-text text-transparent">
              Success
            </span>{" "}
            with AI
          </motion.h1>

          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.2 }}
            className="mt-6 text-lg md:text-xl text-muted-foreground max-w-2xl mx-auto leading-relaxed"
          >
            Explainable machine learning for startup success prediction. Our
            tuned XGBoost classifier learns from funding, timing, geography, and
            industry signals, then pairs every probability estimate with SHAP
            feature attribution for transparent decisions.
          </motion.p>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.3 }}
            className="mt-8 flex flex-col sm:flex-row items-center justify-center gap-4"
          >
            <Link
              href="/dashboard"
              className="inline-flex items-center justify-center rounded-lg bg-primary text-primary-foreground hover:bg-primary/80 h-10 gap-2 px-5 text-sm font-medium transition-all"
            >
              Try Prediction
              <ArrowRight className="ml-1 h-4 w-4" />
            </Link>
            <Link
              href="/features"
              className="inline-flex items-center justify-center rounded-full border border-border bg-background hover:bg-muted hover:text-foreground h-10 gap-2 px-5 text-sm font-medium transition-all"
            >
              <BarChart3 className="h-4 w-4" />
              Learn More
            </Link>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.4 }}
            className="mt-6 flex items-center justify-center gap-2 text-sm text-muted-foreground"
          >
            <Shield className="h-4 w-4 text-emerald-500" />
            <span>No training data required &middot; Instant results</span>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.5 }}
            className="mt-10 grid grid-cols-2 md:grid-cols-4 gap-4 max-w-2xl mx-auto"
          >
            {stats.map((stat) => (
              <div key={stat.label} className="p-3 rounded-xl bg-muted/50 border border-border/50">
                <div className="text-xl md:text-2xl font-bold tracking-tight">
                  <AnimatedCounter
                    end={stat.value}
                    decimals={stat.decimals}
                    suffix={stat.suffix || ""}
                    prefix={stat.prefix || ""}
                  />
                </div>
                <div className="text-xs text-muted-foreground mt-0.5">{stat.label}</div>
              </div>
            ))}
          </motion.div>
        </div>
      </div>
    </section>
  );
}

