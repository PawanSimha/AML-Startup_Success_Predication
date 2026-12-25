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

import {
  Activity,
  Briefcase,
  Clock,
  Crosshair,
  DollarSign,
  Globe,
  Layers,
  ShieldAlert,
  Target,
  TrendingUp,
  type LucideIcon,
} from "lucide-react";
import type { IntelligenceResponse } from "@/lib/types";

export function formatCurrency(value: number): string {
  if (value >= 1e9) return `$${(value / 1e9).toFixed(2)}B`;
  if (value >= 1e6) return `$${(value / 1e6).toFixed(1)}M`;
  if (value >= 1e3) return `$${(value / 1e3).toFixed(0)}K`;
  return `$${value.toFixed(0)}`;
}

export function scoreColor(value: number, inverted = false): string {
  const v = inverted ? 100 - value : value;
  if (v >= 65) return "#10b981";
  if (v >= 45) return "#f59e0b";
  return "#ef4444";
}

export function healthLabel(score: number): string {
  if (score >= 65) return "Strong";
  if (score >= 45) return "Moderate";
  return "Fragile";
}

export function riskLabel(score: number): string {
  if (score >= 65) return "High risk";
  if (score >= 45) return "Elevated";
  return "Contained";
}

interface FundingStrength {
  label: string;
  score: number;
  color: string;
}

export function fundingStrength(assessment: string): FundingStrength {
  const text = assessment.toLowerCase();
  if (/(strong|excellent|top|top-tier|healthy|robust|above)/.test(text)) {
    return { label: "Strong", score: 85, color: "#10b981" };
  }
  if (/(weak|poor|below|bottom|low|insufficient)/.test(text)) {
    return { label: "Weak", score: 30, color: "#ef4444" };
  }
  return { label: "Moderate", score: 55, color: "#f59e0b" };
}

export interface GrowthPotential {
  score: number;
  label: string;
  color: string;
}

export function growthPotential(result: IntelligenceResponse): GrowthPotential {
  const score = Math.round(
    result.success_probability * 0.5 + result.startup_health_score * 0.5,
  );
  const label = score >= 65 ? "High" : score >= 45 ? "Moderate" : "Low";
  return { score, label, color: scoreColor(score) };
}

interface FactorClass {
  icon: LucideIcon;
  tag: string;
  context: string;
}

const FACTOR_PATTERNS: Array<{ re: RegExp; icon: LucideIcon; tag: string; context: string }> = [
  {
    re: /\bfund|capital|raise|invest|dollar|amount|total|money|equity|valuation/i,
    icon: DollarSign,
    tag: "Funding",
    context: "Capital position shapes the outlook.",
  },
  {
    re: /\bround|tranche|financing|investors|backers/i,
    icon: Layers,
    tag: "Rounds",
    context: "Funding cadence influences momentum.",
  },
  {
    re: /seed|early|growth|late|series|stage|series/i,
    icon: Activity,
    tag: "Stage",
    context: "Stage signals how mature the venture is.",
  },
  {
    re: /\bcat(e|egory)|industr|sector|market|vertical/i,
    icon: Briefcase,
    tag: "Industry",
    context: "Sector dynamics shape the forecast.",
  },
  {
    re: /\bcountr|region|global|international|geo|headquarter|location/i,
    icon: Globe,
    tag: "Geography",
    context: "Market reach and footprint matter.",
  },
  {
    re: /\bage|founded|mature|young|early|tenure|old/i,
    icon: Clock,
    tag: "Maturity",
    context: "Company age informs resilience.",
  },
  {
    re: /\btr(action|aff)|revenue|user|customer|growth|adoption|traction/i,
    icon: TrendingUp,
    tag: "Traction",
    context: "Momentum supports the outlook.",
  },
  {
    re: /\bcompet|crowd|saturat|rival/i,
    icon: Crosshair,
    tag: "Competition",
    context: "Competitive pressure applies here.",
  },
  {
    re: /\brisk|weak|fail|declin|struggl|slow|lack|limited|below|high/i,
    icon: ShieldAlert,
    tag: "Exposure",
    context: "This area raises concern.",
  },
];

export function classifyFactor(text: string): FactorClass {
  const match = FACTOR_PATTERNS.find((p) => p.re.test(text));
  return (
    match ?? {
      icon: Target,
      tag: "Driver",
      context: "A notable contributor to the forecast.",
    }
  );
}

export function impactByIndex(index: number): "High" | "Medium" | "Low" {
  if (index === 0) return "High";
  if (index <= 2) return "Medium";
  return "Low";
}

export function recommendationPriority(index: number): "High" | "Medium" | "Low" {
  if (index === 0) return "High";
  if (index <= 2) return "Medium";
  return "Low";
}

function lowerFirst(s: string): string {
  if (!s) return s;
  return s.charAt(0).toLowerCase() + s.slice(1);
}

export function buildNarrative(result: IntelligenceResponse): string {
  const pct = result.success_probability.toFixed(1);
  const successful = result.predicted_outcome === "Likely Successful";
  const fs = fundingStrength(result.funding_assessment);
  const topPos = result.top_positive_factors[0];
  const topRisk = result.top_risk_factors[0];
  const rec = result.recommendations[0];

  const outcome = successful
    ? "a strong candidate for success"
    : "a higher-risk opportunity";

  const sentences: string[] = [
    `At a ${pct}% success probability, this venture reads as ${outcome}.`,
    `Business health scores ${result.startup_health_score}/100 (${healthLabel(
      result.startup_health_score,
    )}), while investor risk sits at ${result.investor_risk_score}/100 (${riskLabel(
      result.investor_risk_score,
    )}).`,
    `Relative to peers, the funding position is ${fs.label.toLowerCase()}.`,
  ];

  if (topPos) sentences.push(`The clearest tailwind is ${lowerFirst(topPos)}.`);
  if (topRisk) sentences.push(`The principal headwind is ${lowerFirst(topRisk)}.`);
  if (rec) sentences.push(`The highest-leverage next step is to ${lowerFirst(rec)}.`);

  return sentences.join(" ");
}

export function buildFallbackShap(
  result: IntelligenceResponse,
): Record<string, number> {
  const values: Record<string, number> = {};
  result.top_positive_factors.forEach((f, i) => {
    values[f] = Number((0.12 - i * 0.03).toFixed(3));
  });
  result.top_risk_factors.forEach((f, i) => {
    values[f] = Number((-0.12 + i * 0.03).toFixed(3));
  });
  return values;
}

export function deriveMetrics(input: {
  founded_at?: string | null;
  first_funding_at?: string | null;
  last_funding_at?: string | null;
}): { companyAgeYears: number | null; timeToFirstFundingDays: number | null } {
  const founded = input.founded_at ? new Date(input.founded_at) : null;
  const firstFunding = input.first_funding_at
    ? new Date(input.first_funding_at)
    : null;
  const lastFunding = input.last_funding_at ? new Date(input.last_funding_at) : null;

  const anchor = lastFunding ?? founded;
  const companyAgeYears =
    founded && anchor && anchor.getTime() >= founded.getTime()
      ? Math.max(0, (anchor.getTime() - founded.getTime()) / 86_400_000 / 365.25)
      : null;

  const timeToFirstFundingDays =
    founded && firstFunding && firstFunding.getTime() >= founded.getTime()
      ? Math.round((firstFunding.getTime() - founded.getTime()) / 86_400_000)
      : null;

  return {
    companyAgeYears:
      companyAgeYears === null ? null : Math.round(companyAgeYears * 10) / 10,
    timeToFirstFundingDays,
  };
}
