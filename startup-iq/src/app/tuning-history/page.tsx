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
import { Card, CardContent } from "@/components/ui/card";
import { Table, TableBody, TableHeader, TableRow, TableCell } from "@/components/ui/table";
import type { ModelInfo } from "@/lib/types";
import { TUNING_HISTORY_DATA } from "@/lib/tuning-history-data";
import { cn } from "@/lib/utils";

type ModelCardProps = {
  model: ModelInfo;
};

const ModelCard: React.FC<ModelCardProps> = ({ model }) => {
  const [showDetails, setShowDetails] = useState(false);

  return (
    <Card className="max-w-sm">
      <CardContent>
        <h3 className="font-semibold text-lg mb-2">
          {model.display}
        </h3>
        <div className="space-y-1 text-sm">
          <div>
            <span className="font-medium">Baseline Accuracy:</span>
            {model.baselineMetrics?.accuracy !== undefined
              ? `${model.baselineMetrics.accuracy.toFixed(4)}`
              : "N/A"}
          </div>
          <div>
            <span className="font-medium">Tuned Accuracy:</span>
            {model.tunedMetrics?.accuracy !== undefined
              ? `${model.tunedMetrics.accuracy.toFixed(4)}`
              : "N/A"}
          </div>
          <div>
            <span className="font-medium">ROC-AUC Baseline:</span>
            {model.baselineMetrics?.roc_auc !== undefined
              ? `${model.baselineMetrics.roc_auc.toFixed(4)}`
              : "N/A"}
          </div>
          <div>
            <span className="font-medium">ROC-AUC Tuned:</span>
            {model.tunedMetrics?.roc_auc !== undefined
              ? `${model.tunedMetrics.roc_auc.toFixed(4)}`
              : "N/A"}
          </div>
        </div>
        <Badge
          variant="secondary"
          className="mt-2"
          onClick={() => setShowDetails(!showDetails)}
        >
          {showDetails ? "Hide Details" : "Show Details"}
        </Badge>
        {showDetails && (
          <div className="mt-2 pt-2 border-t border-border">
            <p className="text-xs text-muted-foreground">
              Best Hyperparameters: {JSON.stringify(model.bestParams)}
            </p>
            <p className="text-xs text-muted-foreground">
              HPO Trials: {model.hpoTrials}, Time: {model.hpoTimeSeconds?.toFixed(
                1
              )}s
            </p>
            <p className="text-xs text-muted-foreground">
              Tuning Improved: {model.tuningImproved ? "Yes" : "No"}
            </p>
          </div>
        )}
      </CardContent>
    </Card>
  );
};

export default function TuningHistoryPage() {
  const [models, setModels] = useState<ModelInfo[]>(TUNING_HISTORY_DATA);

  return (
    <main className="p-4 sm:p-6 lg:p-8">
      <h1 className="text-3xl font-bold text-primary mb-6">
        Tuning History: SVM &amp; Random Forest
      </h1>

      <p className="text-muted-foreground text-lg mb-8">
        This page documents the baseline → hyperparameter optimization → tuned
        experiment for SVM and Random Forest models. Both models were trained
        on an 80/20 stratified split of the featured startups dataset, tuned
        with Optuna using 5-fold cross-validation accuracy scoring, and re-
        evaluated on the held-out test set. Tuned accuracy improved for both
        models compared to their respective baselines.
      </p>

      <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        {models.map((model, idx) => (
          <ModelCard key={idx} model={model} />
        ))}
      </div>

      <div className="mt-8 pt-8 border-t border-border">
        <h2 className="text-xl font-semibold text-primary mb-4">
          Experiment Summary
        </h2>
        <Table>
          <TableHeader>
            <TableRow>
              <TableCell>Model</TableCell>
              <TableCell>Baseline Acc</TableCell>
              <TableCell>Tuned Acc</TableCell>
              <TableCell>Δ Accuracy</TableCell>
              <TableCell>Baseline ROC-AUC</TableCell>
              <TableCell>Tuned ROC-AUC</TableCell>
              <TableCell>Δ ROC-AUC</TableCell>
            </TableRow>
          </TableHeader>
          <TableBody>
            {models.map((model, idx) => {
              const baselineAcc = model.baselineMetrics?.accuracy ?? 0;
              const tunedAcc = model.tunedMetrics?.accuracy ?? 0;
              const baselineRoc = model.baselineMetrics?.roc_auc ?? 0;
              const tunedRoc = model.tunedMetrics?.roc_auc ?? 0;
              const accDelta = tunedAcc - baselineAcc;
              const rocDelta = tunedRoc - baselineRoc;

              return (
                <TableRow key={idx}>
                  <TableCell>{model.display}</TableCell>
                  <TableCell>{baselineAcc.toFixed(4)}</TableCell>
                  <TableCell>{tunedAcc.toFixed(4)}</TableCell>
                  <TableCell>
                    <span
                      className={
                        accDelta >= 0 ? "text-positive" : "text-negative"
                      }
                    >
                      {accDelta.toFixed(4)}
                    </span>
                  </TableCell>
                  <TableCell>{baselineRoc.toFixed(4)}</TableCell>
                  <TableCell>{tunedRoc.toFixed(4)}</TableCell>
                  <TableCell>
                    <span
                      className={
                        rocDelta >= 0 ? "text-positive" : "text-negative"
                      }
                    >
                      {rocDelta.toFixed(4)}
                    </span>
                  </TableCell>
                </TableRow>
              );
            })}
          </TableBody>
        </Table>
      </div>
    </main>
  );
}
