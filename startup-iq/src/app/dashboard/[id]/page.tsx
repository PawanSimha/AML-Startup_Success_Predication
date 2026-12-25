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

import { use, useCallback } from "react";
import Link from "next/link";
import { ArrowLeft, History, Trash2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { ResultDashboard } from "@/components/dashboard/ResultDashboard";
import { useHistoryStore } from "@/stores/history-store";
import { useRouter } from "next/navigation";
import { toast } from "sonner";

export default function PredictionDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = use(params);
  const router = useRouter();
  const records = useHistoryStore((s) => s.records);
  const deleteRecord = useHistoryStore((s) => s.deleteRecord);
  const record = records.find((r) => r.id === id);

  const handleDelete = useCallback(() => {
    deleteRecord(id);
    toast.success("Prediction deleted");
    router.push("/history");
  }, [deleteRecord, id, router]);

  if (!record) {
    return (
      <div className="min-h-screen px-4 py-8">
        <div className="container mx-auto max-w-3xl text-center py-20">
          <h2 className="text-2xl font-bold">Prediction not found</h2>
          <p className="text-muted-foreground mt-2">This prediction may have been deleted.</p>
          <Link
            href="/dashboard"
            className="inline-flex items-center justify-center rounded-lg bg-primary text-primary-foreground hover:bg-primary/80 h-9 gap-1.5 px-2.5 text-sm font-medium whitespace-nowrap transition-all mt-6"
          >
            New Prediction
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen px-4 py-8">
      <div className="container mx-auto max-w-6xl">
        <div className="flex items-center justify-between mb-8">
          <div>
            <Link
              href="/dashboard"
              className="text-sm text-muted-foreground hover:text-foreground inline-flex items-center gap-1 mb-2"
            >
              <ArrowLeft className="h-3.5 w-3.5" />
              Back to Dashboard
            </Link>
            <h1 className="text-2xl font-bold tracking-tight">
              Prediction Result
            </h1>
            <p className="text-xs text-muted-foreground mt-1">
                {new Date(record.timestamp).toLocaleString("en-US")}
            </p>
          </div>
          <div className="flex gap-2">
            <Link
              href="/history"
              className="inline-flex items-center justify-center rounded-lg border border-border bg-background hover:bg-muted hover:text-foreground h-7 gap-1 px-2.5 text-[0.8rem] font-medium whitespace-nowrap transition-all"
            >
              <History className="mr-1.5 h-4 w-4" />
              History
            </Link>
            <Button variant="outline" size="sm" onClick={handleDelete}>
              <Trash2 className="mr-1.5 h-4 w-4" />
              Delete
            </Button>
          </div>
        </div>

        <ResultDashboard
          result={record.result}
          input={record.input}
          shapValues={record.shapValues}
          timestamp={record.timestamp}
        />
      </div>
    </div>
  );
}
