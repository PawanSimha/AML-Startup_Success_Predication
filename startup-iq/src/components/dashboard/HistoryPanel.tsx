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

import { useRouter } from "next/navigation"
import { format } from "date-fns"
import {
  Sheet,
  SheetContent,
  SheetHeader,
  SheetTitle,
  SheetDescription,
} from "@/components/ui/sheet"
import { Button } from "@/components/ui/button"
import { useHistoryStore } from "@/stores/history-store"
import { Trash2, ChevronRight, Clock, BarChart3 } from "lucide-react"

export function HistoryPanel({ children }: { children?: React.ReactNode }) {
  const records = useHistoryStore((s) => s.records)
  const clearHistory = useHistoryStore((s) => s.clearHistory)
  const router = useRouter()

  return (
    <Sheet>
      {children}
      <SheetContent side="right" className="w-80 sm:max-w-sm p-0">
        <SheetHeader className="px-4 pt-4 pb-2 border-b border-border">
          <SheetTitle>Prediction History</SheetTitle>
          <SheetDescription>
            {records.length === 0
              ? "No predictions yet"
              : `${records.length} prediction${records.length === 1 ? "" : "s"} saved`}
          </SheetDescription>
        </SheetHeader>

        {records.length > 0 && (
          <div className="px-4 pt-3 pb-2">
            <Button
              variant="ghost"
              size="sm"
              onClick={clearHistory}
              className="text-xs text-muted-foreground h-7 px-2"
            >
              <Trash2 className="h-3 w-3 mr-1" />
              Clear all
            </Button>
          </div>
        )}

        <div className="flex-1 overflow-y-auto px-4 pb-4">
          {records.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-16 text-center">
              <Clock className="h-8 w-8 text-muted-foreground/50 mb-3" />
              <p className="text-sm text-muted-foreground">No predictions yet</p>
              <p className="text-xs text-muted-foreground/70 mt-1">
                Your prediction history will appear here
              </p>
            </div>
          ) : (
            <div className="space-y-2 pt-2">
              {records.map((record) => {
                const primaryCat = record.input.category_list.split("|")[0] || "N/A"
                const isSuccess = record.result.predicted_outcome === "Likely Successful"

                return (
                  <button
                    key={record.id}
                    onClick={() => {
                      router.push(`/dashboard/${record.id}`)
                    }}
                    className="w-full text-left p-3 rounded-lg border border-border/60 hover:bg-muted/50 hover:border-border transition-all group flex items-start gap-3"
                  >
                    <div className="shrink-0 mt-0.5">
                      <div
                        className={`h-8 w-8 rounded-lg flex items-center justify-center ${
                          isSuccess
                            ? "bg-emerald-100 dark:bg-emerald-950"
                            : "bg-red-100 dark:bg-red-950"
                        }`}
                      >
                        <BarChart3
                          className={`h-4 w-4 ${
                            isSuccess
                              ? "text-emerald-600 dark:text-emerald-400"
                              : "text-red-600 dark:text-red-400"
                          }`}
                        />
                      </div>
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-sm font-medium truncate capitalize">
                          {primaryCat}
                        </span>
                        <ChevronRight className="h-3.5 w-3.5 text-muted-foreground opacity-0 group-hover:opacity-100 transition-opacity shrink-0" />
                      </div>
                      <div className="flex items-center gap-2 mt-0.5">
                        <span
                          className={`text-xs font-medium ${
                            isSuccess
                              ? "text-emerald-600 dark:text-emerald-400"
                              : "text-red-600 dark:text-red-400"
                          }`}
                        >
                          {record.result.success_probability.toFixed(0)}%
                        </span>
                        <span className="text-[10px] text-muted-foreground">
                          {format(record.timestamp, "MMM d, yyyy")}
                        </span>
                      </div>
                    </div>
                  </button>
                )
              })}
            </div>
          )}
        </div>
      </SheetContent>
    </Sheet>
  )
}

