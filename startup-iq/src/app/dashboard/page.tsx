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

import { useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { toast } from "sonner";
import { motion, AnimatePresence } from "framer-motion";
import { ArrowLeft, Clock } from "lucide-react";
import Link from "next/link";
import { PredictionForm } from "@/components/dashboard/PredictionForm";
import { ResultDashboard } from "@/components/dashboard/ResultDashboard";
import { OnboardingState } from "@/components/dashboard/OnboardingState";
import { HistoryPanel } from "@/components/dashboard/HistoryPanel";
import { SheetTrigger } from "@/components/ui/sheet";
import { Button } from "@/components/ui/button";
import { FormSkeleton } from "@/components/shared/LoadingSkeleton";
import { useExplanation } from "@/hooks/use-explanation";
import { useHistoryStore } from "@/stores/history-store";
import type { StartupFeatures } from "@/lib/types";

export default function DashboardPage() {
  const router = useRouter();
  const { explainResult, loading: predicting, error, explain } = useExplanation();
  const addRecord = useHistoryStore((s) => s.addRecord);
  const [lastFormData, setLastFormData] = useState<StartupFeatures | null>(null);
  const result = explainResult?.intelligence ?? null;

  const handleSubmit = useCallback(
    async (data: StartupFeatures) => {
      setLastFormData(data);
      const res = await explain(data);
      if (res) {
        const id = addRecord(data, res.intelligence, res.shap_values);
        toast.success("Prediction complete");
        router.replace(`/dashboard/${id}`, undefined);
      } else {
        toast.error("Prediction failed. Check your inputs and try again.");
      }
    },
    [explain, addRecord, router],
  );

  const handleNewPrediction = useCallback(() => {
    setLastFormData(null);
  }, []);

  return (
    <div className="min-h-screen px-4 py-8">
      <div className="container mx-auto max-w-5xl">
        <div className="flex items-center justify-between mb-8">
          <div>
            <Link
              href="/"
              className="text-sm text-muted-foreground hover:text-foreground inline-flex items-center gap-1 mb-2"
            >
              <ArrowLeft className="h-3.5 w-3.5" />
              Back to Home
            </Link>
            <h1 className="text-3xl font-bold tracking-tight">Prediction Dashboard</h1>
            <p className="text-muted-foreground mt-1">
              Enter startup details to generate an intelligence report.
            </p>
          </div>
          <HistoryPanel>
            <SheetTrigger
              render={
                <Button
                  variant="outline"
                  size="sm"
                  className="h-8 gap-1.5 text-xs"
                />
              }
            >
              <Clock className="h-3.5 w-3.5" />
              History
            </SheetTrigger>
          </HistoryPanel>
        </div>

        <div className="grid lg:grid-cols-[45%_1fr] gap-8">
          <div>
            <AnimatePresence mode="wait">
              {predicting ? (
                <motion.div
                  key="skeleton"
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  exit={{ opacity: 0 }}
                >
                  <FormSkeleton />
                </motion.div>
              ) : (
                <motion.div
                  key="form"
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  exit={{ opacity: 0 }}
                >
                  <PredictionForm onSubmit={handleSubmit} loading={predicting} />
                </motion.div>
              )}
            </AnimatePresence>
          </div>

          <div>
            {error && (
              <div className="p-4 rounded-xl bg-red-50 border border-red-200 text-red-700 text-sm dark:bg-red-950 dark:border-red-800 dark:text-red-300">
                {error}
              </div>
            )}

            {result && !predicting && (
              <>
                <ResultDashboard
                  result={result}
                  input={lastFormData}
                  shapValues={explainResult?.shap_values}
                  onNewPrediction={handleNewPrediction}
                />
              </>
            )}

            {!result && !predicting && <OnboardingState />}
          </div>
        </div>
      </div>
    </div>
  );
}
