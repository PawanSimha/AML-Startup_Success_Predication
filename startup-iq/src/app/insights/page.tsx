import type { Metadata } from "next";
import { Database } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { OverviewSection } from "@/components/insights/OverviewSection";
import { ColumnsQualitySection } from "@/components/insights/ColumnsQualitySection";
import { DistributionsSection } from "@/components/insights/DistributionsSection";
import { CorrelationsSection } from "@/components/insights/CorrelationsSection";
import { FeaturesTargetSection } from "@/components/insights/FeaturesTargetSection";
import { PipelineReportsSection } from "@/components/insights/PipelineReportsSection";

export const metadata: Metadata = {
  title: "ML Data Diagnostics | StartupIQ",
  description:
    "Interactive diagnostics for the StartupIQ machine learning data pipeline — data quality, distributions, correlations, feature engineering, and model flow.",
};

const SECTIONS = [
  { id: "overview", label: "Overview" },
  { id: "columns", label: "Columns & Quality" },
  { id: "distributions", label: "Distributions" },
  { id: "correlation", label: "Correlations" },
  { id: "target", label: "Features & Target" },
  { id: "pipeline", label: "Pipeline & Reports" },
];

export default function InsightsPage() {
  return (
    <div className="container mx-auto px-4 py-8 lg:py-12">
      <div className="mb-8 text-center">
        <Badge
          variant="secondary"
          className="rounded-full px-3 py-1 text-xs font-semibold tracking-wide bg-primary/10 text-primary border border-primary/20 mb-3"
        >
          <Database className="mr-1.5 h-3.5 w-3.5" /> ML Data Diagnostics
        </Badge>
        <h1 className="text-3xl sm:text-4xl font-bold tracking-tight">
          Inside the ML data pipeline
        </h1>
        <p className="mt-2 max-w-2xl mx-auto text-sm text-muted-foreground">
          Trace the dataset used to train StartupIQ — from raw records through feature engineering to the model-ready matrix.
        </p>
      </div>

      <div className="grid gap-8 lg:grid-cols-[180px_1fr]">
        <aside className="hidden lg:block">
          <nav className="sticky top-24 space-y-0.5">
            <p className="text-[10px] font-semibold uppercase tracking-wide text-muted-foreground px-2 mb-1.5">
              Sections
            </p>
            {SECTIONS.map((s) => (
              <a
                key={s.id}
                href={`#${s.id}`}
                className="block rounded-md px-2 py-1.5 text-xs text-muted-foreground transition-colors hover:bg-muted hover:text-foreground"
              >
                {s.label}
              </a>
            ))}
          </nav>
        </aside>

        <div className="min-w-0 space-y-12">
          <OverviewSection />
          <ColumnsQualitySection />
          <DistributionsSection />
          <CorrelationsSection />
          <FeaturesTargetSection />
          <PipelineReportsSection />
        </div>
      </div>
    </div>
  );
}
