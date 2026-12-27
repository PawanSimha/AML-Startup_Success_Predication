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
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { StatusDot } from "@/components/shared/StatusDot";
import { api } from "@/lib/api-client";
import type { HealthResponse, VersionResponse } from "@/lib/types";
import { CheckCircle2, XCircle } from "lucide-react";

const endpoints = [
  {
    method: "GET",
    path: "/health",
    desc: "Combined liveness/readiness probe with model metadata",
    body: null,
    response: "{ status, model_loaded, model_name, model_version, roc_auc, uptime_seconds }",
  },
  {
    method: "GET",
    path: "/health/live",
    desc: "Simple liveness probe for container orchestrators",
    body: null,
    response: '{ "status": "alive" }',
  },
  {
    method: "GET",
    path: "/health/ready",
    desc: "Readiness probe — 200 only when model is loaded",
    body: null,
    response: '{ "status": "ready", "model": "best_model" }',
  },
  {
    method: "GET",
    path: "/version",
    desc: "Full model version metadata including training metrics",
    body: null,
    response: "{ app_version, model_version, model_name, training_metrics }",
  },
  {
    method: "POST",
    path: "/predict",
    desc: "Submit startup attributes → full intelligence assessment",
    body: "StartupFeatures JSON",
    response: "IntelligenceResponse (health score, risk, factors, recommendations)",
  },
  {
    method: "POST",
    path: "/explain",
    desc: "Same as /predict + SHAP feature attribution values",
    body: "StartupFeatures JSON",
    response: "ExplainResponse (includes shap_values + intelligence)",
  },
];

export default function ApiDocsPage() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [version, setVersion] = useState<VersionResponse | null>(null);
  const [error, setError] = useState(false);

  useEffect(() => {
    Promise.all([api.health(), api.version()])
      .then(([h, v]) => {
        setHealth(h);
        setVersion(v);
      })
      .catch(() => setError(true));
  }, []);

  return (
    <div className="min-h-screen px-4 py-8">
      <div className="container mx-auto max-w-5xl">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <Badge variant="secondary" className="mb-4">
            API Documentation
          </Badge>
          <h1 className="text-3xl md:text-4xl font-bold tracking-tight">
            API Reference
          </h1>
          <p className="text-muted-foreground mt-2 max-w-xl">
            REST API for startup success prediction and intelligence.
          </p>
        </motion.div>

        <div className="grid md:grid-cols-3 gap-4 mb-8">
          <Card>
            <CardContent className="p-4 flex items-center gap-3">
              <StatusDot
                status={
                  error ? "offline" : health?.model_loaded ? "online" : "degraded"
                }
              />
              <div>
                <div className="text-xs text-muted-foreground">Status</div>
                <div className="font-medium text-sm">
                  {error ? "Offline" : health?.model_loaded ? "Online" : "Degraded"}
                </div>
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4 flex items-center gap-3">
              <CheckCircle2 className="h-5 w-5 text-primary" />
              <div>
                <div className="text-xs text-muted-foreground">Version</div>
                <div className="font-medium text-sm">
                  {version?.app_version ?? "—"}
                </div>
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4 flex items-center gap-3">
              {health ? (
                <CheckCircle2 className="h-5 w-5 text-emerald-500" />
              ) : (
                <XCircle className="h-5 w-5 text-muted-foreground" />
              )}
              <div>
                <div className="text-xs text-muted-foreground">Uptime</div>
                <div className="font-medium text-sm">
                  {health
                    ? `${Math.floor(health.uptime_seconds / 60)}m ${Math.round(health.uptime_seconds % 60)}s`
                    : "—"}
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        <div className="space-y-6">
          {endpoints.map((ep, i) => (
            <motion.div
              key={ep.path}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.05 }}
            >
              <Card>
                <CardHeader className="pb-3">
                  <div className="flex items-center gap-3">
                    <Badge
                      variant={ep.method === "GET" ? "default" : "secondary"}
                      className="font-mono text-xs"
                    >
                      {ep.method}
                    </Badge>
                    <CardTitle className="text-sm font-mono">{ep.path}</CardTitle>
                  </div>
                </CardHeader>
                <CardContent className="space-y-3">
                  <p className="text-sm text-muted-foreground">{ep.desc}</p>
                  {ep.body && (
                    <div>
                      <div className="text-xs font-medium text-muted-foreground mb-1">
                        Request Body
                      </div>
                      <pre className="text-xs bg-muted p-3 rounded-lg overflow-x-auto">
                        {`{
  "funding_total_usd": 5000000,
  "funding_rounds": 4,
  "country_code": "USA",
  "category_list": "software|saas",
  "founded_at": "2015-03-01"
}`}
                      </pre>
                    </div>
                  )}
                  <div>
                    <div className="text-xs font-medium text-muted-foreground mb-1">
                      Response
                    </div>
                    <pre className="text-xs bg-muted p-3 rounded-lg overflow-x-auto">
                      {ep.response}
                    </pre>
                  </div>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>

        <Card className="mt-8">
          <CardHeader>
            <CardTitle className="text-sm">cURL Example</CardTitle>
          </CardHeader>
          <CardContent>
            <pre className="text-xs bg-muted p-4 rounded-lg overflow-x-auto">
              {`curl -X POST ${process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:5001"}/predict \\
  -H "Content-Type: application/json" \\
  -d '{
    "funding_total_usd": 5000000,
    "funding_rounds": 4,
    "country_code": "USA",
    "category_list": "software|saas",
    "founded_at": "2015-03-01",
    "first_funding_at": "2016-01-15",
    "last_funding_at": "2021-06-30"
  }'`}
            </pre>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
