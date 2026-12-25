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

import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import type { ModelInfo } from "@/lib/types";

interface ModelComparisonTableProps {
  models: ModelInfo[];
  bestModel: string;
}

export function ModelComparisonTable({
  models,
  bestModel,
}: ModelComparisonTableProps) {
  return (
    <div className="rounded-xl border">
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>Model</TableHead>
            <TableHead className="text-right">ROC-AUC</TableHead>
            <TableHead className="text-right">F1 Score</TableHead>
            <TableHead className="text-right">Accuracy</TableHead>
            <TableHead className="text-right">Training Time</TableHead>
            <TableHead className="text-right">Tuned</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {models.map((model) => {
            const isBest = model.name === bestModel;
            return (
              <TableRow key={model.name} className={isBest ? "bg-primary/5" : ""}>
                <TableCell className="font-medium">
                  <div className="flex items-center gap-2">
                    {model.display}
                    {isBest && (
                      <Badge variant="secondary" className="text-[10px] px-1.5 py-0">
                        BEST
                      </Badge>
                    )}
                  </div>
                </TableCell>
                <TableCell className="text-right font-mono text-sm">
                  {model.metrics.roc_auc.toFixed(4)}
                </TableCell>
                <TableCell className="text-right font-mono text-sm">
                  {model.metrics.f1.toFixed(4)}
                </TableCell>
                <TableCell className="text-right font-mono text-sm">
                  {(model.metrics.accuracy * 100).toFixed(2)}%
                </TableCell>
                <TableCell className="text-right font-mono text-sm">
                  {model.training_time.toFixed(2)}s
                </TableCell>
                <TableCell className="text-right">
                  {model.tuned ? (
                    <Badge variant="default">Yes</Badge>
                  ) : (
                    <Badge variant="outline">No</Badge>
                  )}
                </TableCell>
              </TableRow>
            );
          })}
        </TableBody>
      </Table>
    </div>
  );
}
