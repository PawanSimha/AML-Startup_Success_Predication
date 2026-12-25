"use client";

import { Database } from "lucide-react";
import { DATASET_OVERVIEW } from "@/lib/insights-data";
import { SectionHeader } from "./SectionHeader";

export function OverviewSection() {
  const topStats = DATASET_OVERVIEW.filter((s) =>
    ["Original Dataset Size", "Processed Dataset Size", "Selected Features", "Target Variable"].includes(s.label)
  );
  const extraStats = DATASET_OVERVIEW.filter((s) =>
    ["Original Features", "Engineered Features", "Training Samples", "Testing Samples"].includes(s.label)
  );

  return (
    <section id="overview" className="scroll-mt-20">
      <SectionHeader
        title="ML Data Pipeline Overview"
        description="From raw records to the model-ready training matrix that powers StartupIQ."
        icon={<Database className="h-5 w-5" />}
      />
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-4">
        {topStats.map((stat) => (
          <div key={stat.label} className="rounded-lg border border-border/60 bg-card p-4">
            <p className="text-xs text-muted-foreground uppercase tracking-wide">{stat.label}</p>
            <p className="mt-1 text-sm font-semibold leading-snug">{stat.value}</p>
            {stat.hint && <p className="mt-1 text-[11px] text-muted-foreground/80 leading-tight">{stat.hint}</p>}
          </div>
        ))}
      </div>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        {extraStats.map((stat) => (
          <div key={stat.label} className="rounded-lg border border-border/60 bg-card p-3">
            <p className="text-[11px] text-muted-foreground">{stat.label}</p>
            <p className="mt-0.5 text-xs font-semibold">{stat.value}</p>
            {stat.hint && <p className="mt-0.5 text-[10px] text-muted-foreground/80">{stat.hint}</p>}
          </div>
        ))}
      </div>
    </section>
  );
}
