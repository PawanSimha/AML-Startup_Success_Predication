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

import dynamic from "next/dynamic";
import { motion } from "framer-motion";
import { toast } from "sonner";
import { Share2, RotateCcw, FileDown } from "lucide-react";
import { Button } from "@/components/ui/button";
import { SectionHeading } from "@/components/dashboard/result/SectionHeading";
import type { IntelligenceResponse, StartupFeatures } from "@/lib/types";

const ReportDownloadButton = dynamic(
  () =>
    import("@/components/dashboard/ReportDownloadButton").then(
      (mod) => mod.ReportDownloadButton,
    ),
  { ssr: false },
);

interface ReportActionsProps {
  result: IntelligenceResponse;
  input?: StartupFeatures | null;
  onNewPrediction?: () => void;
}

export function ReportActions({
  result,
  input,
  onNewPrediction,
}: ReportActionsProps) {
  const handleShare = async () => {
    const url = window.location.href;
    try {
      if (!navigator.clipboard?.writeText) {
        throw new Error("Clipboard API unavailable");
      }
      await navigator.clipboard.writeText(url);
      toast.success("Report URL copied to clipboard");
    } catch {
      try {
        const textarea = document.createElement("textarea");
        textarea.value = url;
        textarea.setAttribute("readonly", "");
        textarea.style.position = "fixed";
        textarea.style.opacity = "0";
        document.body.appendChild(textarea);
        textarea.select();
        const copied = document.execCommand("copy");
        document.body.removeChild(textarea);
        if (!copied) throw new Error("Copy command failed");
        toast.success("Report URL copied to clipboard");
      } catch {
        toast.error("Failed to copy URL");
      }
    }
  };

  return (
    <motion.section
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, ease: [0.25, 0.1, 0.25, 1] as [number, number, number, number] }}
    >
      <SectionHeading
        index="08 · Deliverables"
        title="Report Actions"
        description="Export, share, or start a fresh analysis."
      />
      <div className="flex flex-wrap items-center gap-3">
        {input && (
          <ReportDownloadButton result={result} input={input} label="Download Report" />
        )}
        <Button variant="outline" onClick={handleShare}>
          <Share2 className="mr-2 h-4 w-4" />
          Share
        </Button>
        {onNewPrediction && (
          <Button variant="outline" onClick={onNewPrediction}>
            <RotateCcw className="mr-2 h-4 w-4" />
            New Prediction
          </Button>
        )}
        <span className="hidden text-xs text-muted-foreground sm:flex">
          <FileDown className="mr-1 h-3.5 w-3.5" />
          PDF includes the full intelligence report
        </span>
      </div>
    </motion.section>
  );
}
