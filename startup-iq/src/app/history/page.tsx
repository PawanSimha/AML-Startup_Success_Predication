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

import Link from "next/link";
import { ArrowLeft, Trash2, Clock, BarChart3 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { useHistoryStore } from "@/stores/history-store";
import { toast } from "sonner";
import { motion, AnimatePresence } from "framer-motion";

export default function HistoryPage() {
  const records = useHistoryStore((s) => s.records);
  const deleteRecord = useHistoryStore((s) => s.deleteRecord);
  const clearHistory = useHistoryStore((s) => s.clearHistory);

  const handleClear = () => {
    clearHistory();
    toast.success("History cleared");
  };

  return (
    <div className="min-h-screen px-4 py-8">
      <div className="container mx-auto max-w-4xl">
        <div className="flex items-center justify-between mb-8">
          <div>
            <Link
              href="/dashboard"
              className="text-sm text-muted-foreground hover:text-foreground inline-flex items-center gap-1 mb-2"
            >
              <ArrowLeft className="h-3.5 w-3.5" />
              Back to Dashboard
            </Link>
            <h1 className="text-3xl font-bold tracking-tight">Prediction History</h1>
            <p className="text-muted-foreground mt-1">
              {records.length} saved prediction{records.length !== 1 ? "s" : ""}
            </p>
          </div>
          {records.length > 0 && (
            <Button variant="outline" size="sm" onClick={handleClear}>
              <Trash2 className="mr-1.5 h-4 w-4" />
              Clear All
            </Button>
          )}
        </div>

        {records.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-20 text-center">
            <div className="h-16 w-16 rounded-2xl bg-muted flex items-center justify-center mb-4">
              <Clock className="h-8 w-8 text-muted-foreground" />
            </div>
            <h3 className="font-semibold text-lg">No history yet</h3>
            <p className="text-sm text-muted-foreground mt-1 max-w-sm">
              Predictions you make will be saved here for later review.
            </p>
          <Link
            href="/dashboard"
            className="inline-flex items-center justify-center rounded-lg bg-primary text-primary-foreground hover:bg-primary/80 h-9 gap-1.5 px-2.5 text-sm font-medium whitespace-nowrap transition-all"
          >
            Make a Prediction
          </Link>
          </div>
        ) : (
          <AnimatePresence>
            <div className="space-y-3">
              {records.map((record, i) => (
                <motion.div
                  key={record.id}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, x: -20 }}
                  transition={{ delay: i * 0.03 }}
                >
                  <Link href={`/dashboard/${record.id}`}>
                    <Card className="hover:shadow-md transition-all duration-200 group">
                      <CardContent className="p-4 flex items-center justify-between">
                        <div className="flex items-center gap-4 min-w-0">
                          <div className="h-10 w-10 rounded-xl bg-primary/10 flex items-center justify-center shrink-0">
                            <BarChart3 className="h-5 w-5 text-primary" />
                          </div>
                          <div className="min-w-0">
                            <div className="flex items-center gap-2">
                              <span className="font-medium text-sm">
                                {record.result.predicted_outcome}
                              </span>
                              <Badge
                                variant={
                                  record.result.confidence === "High"
                                    ? "default"
                                    : "secondary"
                                }
                                className="text-[10px]"
                              >
                                {record.result.confidence}
                              </Badge>
                            </div>
                            <div className="text-xs text-muted-foreground mt-0.5 truncate">
                              ${record.input.funding_total_usd.toLocaleString("en-US")} &middot;{" "}
                              {record.input.country_code} &middot;{" "}
                              {record.input.category_list.split("|")[0]}
                            </div>
                          </div>
                        </div>
                        <div className="flex items-center gap-4 shrink-0">
                          <div className="text-right hidden sm:block">
                            <div className="text-sm font-semibold">
                              {record.result.success_probability.toFixed(1)}%
                            </div>
                            <div className="text-xs text-muted-foreground">
                              {new Date(record.timestamp).toLocaleDateString("en-US")}
                            </div>
                          </div>
                          <button
                            onClick={(e) => {
                              e.preventDefault();
                              deleteRecord(record.id);
                              toast.success("Prediction deleted");
                            }}
                            className="p-2 rounded-lg opacity-0 group-hover:opacity-100 hover:bg-red-50 dark:hover:bg-red-950 transition-all"
                            aria-label="Delete prediction"
                          >
                            <Trash2 className="h-4 w-4 text-red-500" />
                          </button>
                        </div>
                      </CardContent>
                    </Card>
                  </Link>
                </motion.div>
              ))}
            </div>
          </AnimatePresence>
        )}
      </div>
    </div>
  );
}
