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
  SiPython,
  SiFastapi,
  SiDocker,
} from "react-icons/si";
import { Cpu, BarChart3, Boxes, FlaskConical } from "lucide-react";

const techs = [
  { icon: SiPython, label: "Python 3.11", desc: "Core ML language" },
  { icon: SiFastapi, label: "FastAPI", desc: "Typed model serving" },
  { icon: Cpu, label: "XGBoost", desc: "Production model (0.8146 ROC-AUC)" },
  { icon: BarChart3, label: "Scikit-learn", desc: "Preprocessing & CV" },
  { icon: FlaskConical, label: "Optuna + MLflow", desc: "HPO & experiment tracking" },
  { icon: Boxes, label: "SHAP", desc: "Explainable AI" },
  { icon: SiDocker, label: "Docker", desc: "Container deployment" },
];

export function TechStackSection() {
  return (
    <section className="py-16 px-4 bg-muted/30">
      <div className="container mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="text-center mb-10"
        >
          <h2 className="text-3xl md:text-4xl font-bold tracking-tight">
            Technology Stack
          </h2>
          <p className="mt-2 text-muted-foreground text-sm">
            Advanced ML tooling for training, tuning, explainability, and deployment.
          </p>
        </motion.div>
        <div className="flex flex-wrap justify-center gap-8">
          {techs.map((tech, i) => (
            <motion.div
              key={tech.label}
              initial={{ opacity: 0, scale: 0.9 }}
              whileInView={{ opacity: 1, scale: 1 }}
              viewport={{ once: true }}
              transition={{ delay: i * 0.08 }}
              className="flex flex-col items-center gap-2"
            >
              <div className="h-12 w-12 rounded-xl bg-background border flex items-center justify-center shadow-sm">
                <tech.icon className="h-6 w-6 text-primary" />
              </div>
              <span className="text-sm font-medium">{tech.label}</span>
              <span className="text-xs text-muted-foreground">{tech.desc}</span>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
