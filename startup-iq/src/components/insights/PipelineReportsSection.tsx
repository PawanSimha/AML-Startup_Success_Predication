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


import { useState } from "react";
import Image from "next/image";
import { ArrowRight, Download, Image as ImageIcon } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { SectionHeader } from "./SectionHeader";
import { DATA_PROCESSING_PIPELINE, DOWNLOADABLE_REPORTS, GALLERY_IMAGES } from "@/lib/insights-data";

export function PipelineReportsSection() {
  const [lightbox, setLightbox] = useState<{ src: string; title: string } | null>(null);

  return (
    <section id="pipeline" className="scroll-mt-20">
      <SectionHeader
        title="Pipeline & Reports"
        description="The end-to-end data processing flow and downloadable analysis reports."
        icon={<ArrowRight className="h-5 w-5" />}
      />

      <Card className="mb-4">
        <CardContent className="p-4">
          <p className="text-xs font-medium mb-3">Data Processing Pipeline</p>
          <div className="grid grid-cols-2 sm:grid-cols-5 gap-2">
            {DATA_PROCESSING_PIPELINE.slice(0, 5).map((step, i) => (
              <div key={step.title} className="relative rounded-lg bg-muted/40 p-2.5 text-center">
                {i < 4 && <div className="hidden sm:block absolute top-1/2 -right-1.5 w-3 h-0.5 bg-border" />}
                <p className="text-[10px] font-semibold">{step.title}</p>
                <p className="text-[9px] text-muted-foreground mt-0.5">{step.detail}</p>
              </div>
            ))}
          </div>
          <div className="flex items-center justify-center gap-1.5 py-1 text-[10px] text-muted-foreground">
            <ArrowRight className="h-3 w-3" />
            <span>5 more steps: Encoding → Scaling → Selection → Train/Test → Prediction API</span>
          </div>
        </CardContent>
      </Card>

      <div className="grid md:grid-cols-2 gap-4 mb-4">
        <Card>
          <CardContent className="p-4">
            <p className="text-xs font-medium mb-3 flex items-center gap-1.5">
              <ImageIcon className="h-3.5 w-3.5" /> Visualization Gallery
            </p>
            <div className="grid grid-cols-3 gap-1.5">
              {GALLERY_IMAGES.map((img) => (
                <button
                  key={img.src}
                  onClick={() => setLightbox(img)}
                  className="relative aspect-video rounded-md bg-muted/50 border border-border/40 overflow-hidden hover:border-primary/50 transition-colors"
                >
                  <Image
                    src={img.src}
                    alt={img.title}
                    fill
                    className="object-cover"
                    sizes="(max-width: 768px) 33vw, 150px"
                  />
                </button>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <p className="text-xs font-medium mb-3 flex items-center gap-1.5">
              <Download className="h-3.5 w-3.5" /> Download Reports
            </p>
            <div className="space-y-1.5">
              {DOWNLOADABLE_REPORTS.map((report) => (
                <a
                  key={report.title}
                  href={report.file}
                  download
                  className="flex items-center justify-between rounded-lg bg-muted/40 px-3 py-2 hover:bg-muted/60 transition-colors"
                >
                  <div>
                    <p className="text-xs font-medium">{report.title}</p>
                    <p className="text-[10px] text-muted-foreground">{report.description}</p>
                  </div>
                  <Download className="h-3.5 w-3.5 text-muted-foreground shrink-0" />
                </a>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      {lightbox && (
        <div
          className="fixed inset-0 z-50 bg-black/60 flex items-center justify-center p-4"
          onClick={() => setLightbox(null)}
        >
          <div className="relative max-w-4xl w-full" onClick={(e) => e.stopPropagation()}>
            <div className="relative w-full aspect-video">
              <Image src={lightbox.src} alt={lightbox.title} fill className="rounded-lg shadow-xl object-contain" sizes="(max-width: 1200px) 100vw, 1200px" />
            </div>
            <p className="text-white text-sm text-center mt-2">{lightbox.title}</p>
            <button
              onClick={() => setLightbox(null)}
              className="absolute -top-2 -right-2 h-7 w-7 rounded-full bg-background border shadow flex items-center justify-center text-sm"
            >
              &times;
            </button>
          </div>
        </div>
      )}
    </section>
  );
}

