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
import { HeartPulse, ShieldAlert, TrendingUp, PiggyBank } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import {
  fundingStrength,
  growthPotential,
  healthLabel,
  riskLabel,
  scoreColor,
} from "@/lib/result-analysis";
import type { IntelligenceResponse } from "@/lib/types";

interface BusinessHealthKPIsProps {
  result: IntelligenceResponse;
}

function GaugeRing({
  value,
  color,
  size = 84,
}: {
  value: number;
  color: string;
  size?: number;
}) {
  const strokeWidth = 8;
  const radius = (size - strokeWidth) / 2;
  const circumference = Math.PI * radius;
  const filled = (Math.min(value, 100) / 100) * circumference;

  return (
    <div className="relative" style={{ width: size, height: size / 2 + 8 }}>
      <svg width={size} height={size / 2 + 8} className="overflow-visible">
        <path
          d={`M ${strokeWidth / 2} ${size / 2} A ${radius} ${radius} 0 0 1 ${size - strokeWidth / 2} ${size / 2}`}
          fill="none"
          stroke="hsl(var(--muted))"
          strokeWidth={strokeWidth}
          strokeLinecap="round"
        />
        <motion.path
          d={`M ${strokeWidth / 2} ${size / 2} A ${radius} ${radius} 0 0 1 ${size - strokeWidth / 2} ${size / 2}`}
          fill="none"
          stroke={color}
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeDasharray={circumference}
          initial={{ strokeDashoffset: circumference }}
          animate={{ strokeDashoffset: circumference - filled }}
          transition={{ duration: 0.9, ease: "easeOut", delay: 0.15 }}
        />
      </svg>
      <div className="absolute inset-x-0 bottom-0 text-center font-mono text-lg font-semibold tabular-nums" style={{ color }}>
        {Math.round(value)}
      </div>
    </div>
  );
}

function KpiCard({
  icon,
  label,
  value,
  hint,
  tone,
  ring,
}: {
  icon: React.ReactNode;
  label: string;
  value: number;
  hint: string;
  tone: string;
  ring?: boolean;
}) {
  return (
    <Card className="h-full">
      <CardContent className="p-5">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span
              className="flex h-8 w-8 items-center justify-center rounded-lg"
              style={{ background: `${tone}1a`, color: tone }}
            >
              {icon}
            </span>
            <p className="text-xs font-medium uppercase tracking-wider text-muted-foreground">
              {label}
            </p>
          </div>
        </div>
        {ring ? (
          <div className="mt-4 flex items-center justify-center">
            <GaugeRing value={value} color={tone} />
          </div>
        ) : (
          <div className="mt-4 flex items-baseline gap-1">
            <span className="font-mono text-3xl font-semibold tabular-nums" style={{ color: tone }}>
              {Math.round(value)}
            </span>
            <span className="text-sm text-muted-foreground">/ 100</span>
          </div>
        )}
        <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-muted">
          <motion.div
            initial={{ width: 0 }}
            animate={{ width: `${Math.max(Math.min(value, 100), 2)}%` }}
            transition={{ duration: 0.8, ease: "easeOut", delay: 0.25 }}
            className="h-full rounded-full"
            style={{ background: tone }}
          />
        </div>
        <p className="mt-3 text-xs leading-relaxed text-muted-foreground">{hint}</p>
      </CardContent>
    </Card>
  );
}

export function BusinessHealthKPIs({ result }: BusinessHealthKPIsProps) {
  const growth = growthPotential(result);
  const funding = fundingStrength(result.funding_assessment);

  const healthTone = scoreColor(result.startup_health_score);
  const riskTone = scoreColor(result.investor_risk_score, true);

  return (
    <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
      <KpiCard
        icon={<HeartPulse className="h-4 w-4" />}
        label="Health"
        value={result.startup_health_score}
        tone={healthTone}
        hint={`Overall viability — ${healthLabel(result.startup_health_score)}.`}
        ring
      />
      <KpiCard
        icon={<ShieldAlert className="h-4 w-4" />}
        label="Risk"
        value={result.investor_risk_score}
        tone={riskTone}
        hint={`Investor exposure — ${riskLabel(result.investor_risk_score)}.`}
        ring
      />
      <KpiCard
        icon={<TrendingUp className="h-4 w-4" />}
        label="Growth"
        value={growth.score}
        tone={growth.color}
        hint={`Momentum potential — ${growth.label} trajectory.`}
      />
      <KpiCard
        icon={<PiggyBank className="h-4 w-4" />}
        label="Funding"
        value={funding.score}
        tone={funding.color}
        hint={`Capital position is ${funding.label.toLowerCase()} vs peers.`}
      />
    </div>
  );
}
