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

import { SectionHeading } from "@/components/dashboard/result/SectionHeading";
import { PredictionHero } from "@/components/dashboard/result/PredictionHero";
import { ExecutiveSummary } from "@/components/dashboard/result/ExecutiveSummary";
import { BusinessHealthKPIs } from "@/components/dashboard/result/BusinessHealthKPIs";
import { KeyMetrics } from "@/components/dashboard/result/KeyMetrics";
import { AIExplainability } from "@/components/dashboard/result/AIExplainability";
import { OpportunitiesRisks } from "@/components/dashboard/result/OpportunitiesRisks";
import { RecommendationsSection } from "@/components/dashboard/result/RecommendationsSection";
import { ReportActions } from "@/components/dashboard/result/ReportActions";
import { buildFallbackShap } from "@/lib/result-analysis";
import type { IntelligenceResponse, StartupFeatures } from "@/lib/types";

interface ResultDashboardProps {
  result: IntelligenceResponse;
  input?: StartupFeatures | null;
  shapValues?: Record<string, number> | null;
  timestamp?: number;
  onNewPrediction?: () => void;
}

export function ResultDashboard({
  result,
  input,
  shapValues,
  timestamp,
  onNewPrediction,
}: ResultDashboardProps) {
  const shap = shapValues && Object.keys(shapValues).length > 0
    ? shapValues
    : buildFallbackShap(result);

  return (
    <div className="space-y-10">
      <PredictionHero result={result} timestamp={timestamp} />

      <section aria-labelledby="executive-summary-heading">
        <SectionHeading
          index="02 · Executive Summary"
          title="The Big Picture"
          description="A plain-language interpretation of the model's assessment."
        />
        <ExecutiveSummary result={result} />
      </section>

      <section aria-labelledby="health-heading">
        <SectionHeading
          index="03 · Health Overview"
          title="Business Health"
          description="Core scores and derived indicators behind the verdict."
        />
        <BusinessHealthKPIs result={result} />
      </section>

      {input && <KeyMetrics input={input} />}

      <AIExplainability shapValues={shap} result={result} />

      <OpportunitiesRisks result={result} />

      <RecommendationsSection result={result} />

      <ReportActions
        result={result}
        input={input}
        onNewPrediction={onNewPrediction}
      />
    </div>
  );
}
