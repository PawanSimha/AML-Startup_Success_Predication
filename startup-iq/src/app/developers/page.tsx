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
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Code2, Terminal, GitBranch, Container, ExternalLink, Globe, FlaskConical } from "lucide-react";

const sections = [
  {
    title: "Quick Start",
    icon: Terminal,
    code: `# Clone the repository
git clone https://github.com/PawanSimha/StartupIQ-Startup_Success_Prediction_System.git
cd StartupIQ-Startup_Success_Prediction_System

# Install backend dependencies
python -m venv .venv
.venv\\Scripts\\Activate.ps1  # Windows PowerShell

pip install -r requirements.txt

# Start the ML inference API
uvicorn src.api.app:app --host 0.0.0.0 --port 8000`,
  },
  {
    title: "Frontend Setup",
    icon: Code2,
    code: `# Navigate to the frontend directory
cd startup-iq

# Install dependencies
npm install

# Start the development server
npm run dev

# The app will be available at http://localhost:3000`,
  },
  {
    title: "ML Training Pipeline",
    icon: FlaskConical,
    code: `# Reproduce data preparation and feature engineering
python scripts/run_data_prep.py

# Benchmark models, run HPO, and register artifacts
python scripts/run_training.py

# Audit the model and profile inference performance
python scripts/audit_model.py
python scripts/profile_performance.py`,
  },
  {
    title: "Docker Deployment",
    icon: Container,
    code: `# Build the Docker image
docker build -t startupiq-api .

# Run the container
docker run -p 8000:8000 startupiq-api`,
  },
  {
    title: "Environment Variables",
    icon: GitBranch,
    code: `# Backend (.env)
MLFLOW_TRACKING_URI=./mlruns
MLFLOW_EXPERIMENT_NAME=startup_success_prediction
STRUCTURED=true
LOG_LEVEL=INFO

# Frontend (.env.local)
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000`,
  },
];

const techStack = [
  { category: "Frontend", items: "Next.js 16, React 19, TypeScript, Tailwind CSS v4, base-ui (shadcn/ui), Framer Motion, Recharts" },
  { category: "Backend", items: "Python 3.11, FastAPI, Pydantic v2, Uvicorn" },
  { category: "ML / Explainability", items: "XGBoost, LightGBM, CatBoost, Scikit-learn, Optuna, SHAP (Tree/Linear/Kernel), MLflow" },
  { category: "MLOps / DevOps", items: "Model registry, artifact versioning, health/readiness probes, Docker, Render, structured logging" },
  { category: "Testing", items: "pytest (63 tests), flake8, mypy" },
];

export default function DevelopersPage() {
  return (
    <div className="min-h-screen px-4 py-8">
      <div className="container mx-auto max-w-5xl">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <Badge variant="secondary" className="mb-4">
            ML Engineering Guide
          </Badge>
          <h1 className="text-3xl md:text-4xl font-bold tracking-tight">
            Developer Information
          </h1>
          <p className="text-muted-foreground mt-2 max-w-xl">
            Everything you need to reproduce, develop, and deploy the StartupIQ ML system.
          </p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.08 }}
          className="mb-8"
        >
          <Card className="border-primary/20 bg-gradient-to-br from-primary/5 via-transparent to-transparent dark:from-primary/10">
            <CardContent className="p-6">
              <div className="flex flex-col sm:flex-row items-start gap-5">
                <div className="h-16 w-16 rounded-2xl bg-primary/10 flex items-center justify-center shrink-0">
                  <Code2 className="h-7 w-7 text-primary" />
                </div>
                <div className="flex-1 min-w-0">
                  <h2 className="text-lg font-semibold">Pawan Simha R</h2>
                  <p className="text-sm text-muted-foreground mt-1 leading-relaxed">
                    MCA student at Saptagiri NPS University. Machine learning engineer &middot;
                    AI systems developer &middot; Open-source builder, creating production ML
                    systems that bridge research models with real-world applications.
                  </p>
                  <div className="flex flex-wrap items-center gap-3 mt-4">
                    <a
                      href="https://github.com/PawanSimha"
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-1.5 text-xs font-medium text-muted-foreground hover:text-foreground transition-colors"
                    >
                      <Code2 className="h-4 w-4" />
                      GitHub
                    </a>
                    <a
                      href="https://www.linkedin.com/in/pawansimha/"
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-1.5 text-xs font-medium text-muted-foreground hover:text-foreground transition-colors"
                    >
                      <ExternalLink className="h-4 w-4" />
                      LinkedIn
                    </a>
                    <a
                      href="https://portfolio-pawansimha.vercel.app"
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-1.5 text-xs font-medium text-muted-foreground hover:text-foreground transition-colors"
                    >
                      <Globe className="h-4 w-4" />
                      Portfolio
                    </a>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </motion.div>

        <div className="grid md:grid-cols-2 gap-6 mb-8">
          {sections.map((section, i) => (
            <motion.div
              key={section.title}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.08 }}
            >
              <Card>
                <CardHeader>
                  <CardTitle className="text-sm flex items-center gap-2">
                    <section.icon className="h-4 w-4 text-primary" />
                    {section.title}
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <pre className="text-xs bg-muted p-4 rounded-lg overflow-x-auto leading-relaxed">
                    {section.code}
                  </pre>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>

        <Card>
          <CardHeader>
            <CardTitle className="text-sm">Technology Stack</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid sm:grid-cols-2 gap-4">
              {techStack.map((t) => (
                <div key={t.category}>
                  <div className="text-xs font-medium text-muted-foreground mb-1">
                    {t.category}
                  </div>
                  <div className="text-sm">{t.items}</div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
