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
  Banknote,
  Layers,
  Clock,
  CalendarClock,
  MapPin,
  Briefcase,
} from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { SectionHeading } from "@/components/dashboard/result/SectionHeading";
import { deriveMetrics, formatCurrency } from "@/lib/result-analysis";
import type { StartupFeatures } from "@/lib/types";

interface KeyMetricsProps {
  input: StartupFeatures;
}

export function KeyMetrics({ input }: KeyMetricsProps) {
  const { companyAgeYears, timeToFirstFundingDays } = deriveMetrics(input);
  const primaryCategory = (input.category_list ?? "").split("|")[0] || "—";

  const metrics = [
    {
      icon: <Banknote className="h-4 w-4" />,
      label: "Total funding",
      value: formatCurrency(input.funding_total_usd),
      hint: "Total capital raised to date",
    },
    {
      icon: <Layers className="h-4 w-4" />,
      label: "Funding rounds",
      value: String(input.funding_rounds),
      hint: "Rounds completed so far",
    },
    {
      icon: <Clock className="h-4 w-4" />,
      label: "Company age",
      value: companyAgeYears !== null ? `${companyAgeYears} yrs` : "—",
      hint: "Since founding",
    },
    {
      icon: <CalendarClock className="h-4 w-4" />,
      label: "First funding",
      value:
        timeToFirstFundingDays !== null
          ? `${timeToFirstFundingDays} days`
          : "—",
      hint: "After founding",
    },
    {
      icon: <MapPin className="h-4 w-4" />,
      label: "Location",
      value: input.country_code,
      hint: input.region ?? "—",
    },
    {
      icon: <Briefcase className="h-4 w-4" />,
      label: "Category",
      value: primaryCategory.slice(0, 20) + (primaryCategory.length > 20 ? "…" : ""),
      hint: "Primary industry",
    },
  ];

  return (
    <motion.section
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, ease: [0.25, 0.1, 0.25, 1] as [number, number, number, number] }}
    >
      <SectionHeading
        index="04 · Company Profile"
        title="Key Metrics"
        description="The venture's fundamentals at a glance."
      />
      <div className="grid grid-cols-2 gap-4 sm:grid-cols-3">
        {metrics.map((m) => (
          <Card key={m.label} className="h-full">
            <CardContent className="p-4">
              <div className="flex items-center gap-2 text-muted-foreground">
                {m.icon}
                <span className="text-[11px] font-medium uppercase tracking-wider">
                  {m.label}
                </span>
              </div>
              <p className="mt-2 font-mono text-lg font-semibold tabular-nums text-foreground">
                {m.value}
              </p>
              <p className="mt-1 truncate text-[11px] text-muted-foreground">{m.hint}</p>
            </CardContent>
          </Card>
        ))}
      </div>
    </motion.section>
  );
}
