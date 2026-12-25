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

import { motion } from "framer-motion"
import {
  BarChart3,
  BrainCircuit,
  TrendingUp,
  Shield,
  Lightbulb,
  Globe,
  DollarSign,
  Target,
} from "lucide-react"
import { Card } from "@/components/ui/card"

const features = [
  { icon: BarChart3, label: "Success Probability", desc: "AI-powered success likelihood score" },
  { icon: TrendingUp, label: "Health Score", desc: "Startup health & investor risk assessment" },
  { icon: Target, label: "SHAP Explanation", desc: "Understand what drives each prediction" },
  { icon: Shield, label: "Risk Factors", desc: "Identify key risk signals" },
  { icon: Lightbulb, label: "Recommendations", desc: "Actionable growth insights" },
  { icon: Globe, label: "Industry Benchmark", desc: "Compare against sector peers" },
  { icon: DollarSign, label: "Funding Assessment", desc: "Evaluate capital efficiency" },
  { icon: BrainCircuit, label: "AI Intelligence", desc: "XGBoost trained on 13K+ outcomes" },
]

const steps = [
  { num: 1, text: "Fill in startup details" },
  { num: 2, text: "Generate intelligence report" },
  { num: 3, text: "Download PDF or explore insights" },
]

export function OnboardingState() {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, ease: [0.25, 0.1, 0.25, 1] }}
      className="flex flex-col items-center text-center"
    >
      <Card className="w-full border-border/60 shadow-sm">
        <div className="p-8 space-y-8">
          <div>
            <div className="mx-auto h-14 w-14 rounded-2xl bg-primary/10 flex items-center justify-center mb-4">
              <BrainCircuit className="h-7 w-7 text-primary" />
            </div>
            <h2 className="text-xl font-semibold tracking-tight">Your Intelligence Report</h2>
            <p className="text-sm text-muted-foreground mt-1.5 max-w-md mx-auto">
              Fill in the startup details on the left to generate a comprehensive AI-powered analysis.
            </p>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            {features.map((f, i) => (
              <motion.div
                key={f.label}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 + i * 0.04, duration: 0.3 }}
                className="flex flex-col items-center gap-1.5 p-3 rounded-xl bg-muted/40"
              >
                <f.icon className="h-4 w-4 text-primary" />
                <span className="text-xs font-medium">{f.label}</span>
                <span className="text-[10px] text-muted-foreground leading-tight">{f.desc}</span>
              </motion.div>
            ))}
          </div>

          <div className="flex items-center justify-center gap-4 sm:gap-8">
            {steps.map((s, i) => (
              <div key={s.num} className="flex items-center gap-2">
                <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-primary/10 text-xs font-medium text-primary">
                  {s.num}
                </span>
                <span className="text-xs text-muted-foreground hidden sm:inline">{s.text}</span>
                {i < steps.length - 1 && (
                  <div className="hidden sm:block w-8 h-px bg-border" />
                )}
              </div>
            ))}
          </div>
        </div>
      </Card>
    </motion.div>
  )
}

