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
import {
  ResponsiveContainer, BarChart, Bar, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip,
} from "recharts";
import { BarChart3, PieChart as PieIcon } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { ChartTooltip } from "@/components/shared/ChartTooltip";
import { SectionHeader } from "./SectionHeader";
import {
  FUNDING_HISTOGRAM, COUNTRY_DISTRIBUTION, STATUS_DISTRIBUTION,
} from "@/lib/insights-data";

const PALETTE = [
  "hsl(221 83% 53%)", "hsl(262 83% 58%)", "hsl(291 64% 58%)",
  "hsl(330 81% 60%)", "hsl(12 76% 61%)", "hsl(38 92% 50%)",
  "hsl(142 71% 45%)", "hsl(199 89% 48%)",
];

export function DistributionsSection() {
  const [tab, setTab] = useState("numerical");

  return (
    <section id="distributions" className="scroll-mt-20">
      <SectionHeader
        title="Distributions"
        description="Key numerical and categorical distributions in the dataset."
        icon={<BarChart3 className="h-5 w-5" />}
      />
      <Tabs value={tab} onValueChange={setTab}>
        <TabsList className="mb-4">
          <TabsTrigger value="numerical" className="gap-1.5 text-xs">
            <BarChart3 className="h-3.5 w-3.5" /> Numerical
          </TabsTrigger>
          <TabsTrigger value="categorical" className="gap-1.5 text-xs">
            <PieIcon className="h-3.5 w-3.5" /> Categorical
          </TabsTrigger>
        </TabsList>

        <TabsContent value="numerical">
          <Card>
            <CardContent className="p-4">
              <p className="text-xs font-medium mb-3">Funding Distribution (histogram)</p>
              <div className="h-[250px]">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={FUNDING_HISTOGRAM} margin={{ left: 0, right: 10 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" vertical={false} />
                    <XAxis dataKey="name" tick={{ fontSize: 10 }} interval={0} />
                    <YAxis tick={{ fontSize: 11 }} />
                    <Tooltip content={<ChartTooltip />} />
                    <Bar dataKey="value" fill="hsl(221 83% 53%)" radius={[4, 4, 0, 0]} name="Startups" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
              <p className="text-xs text-muted-foreground mt-2">
                Funding is heavily right-skewed. Most startups raise under $10M. Log-transformation creates the strongest single predictor.
              </p>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="categorical">
          <div className="grid md:grid-cols-2 gap-4">
            <Card>
              <CardContent className="p-4">
                <p className="text-xs font-medium mb-3">Top Countries</p>
                <div className="h-[220px]">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={COUNTRY_DISTRIBUTION} layout="vertical" margin={{ left: 50, right: 10 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" horizontal={false} />
                      <XAxis type="number" tick={{ fontSize: 10 }} />
                      <YAxis type="category" dataKey="name" tick={{ fontSize: 10 }} width={45} />
                      <Tooltip content={<ChartTooltip />} />
                      <Bar dataKey="value" radius={[0, 4, 4, 0]}>
                        {COUNTRY_DISTRIBUTION.map((_, i) => (
                          <Cell key={i} fill={PALETTE[i % PALETTE.length]} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardContent className="p-4">
                <p className="text-xs font-medium mb-3">Raw Status Distribution (66,368 rows)</p>
                <div className="h-[220px] flex items-center justify-center">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={STATUS_DISTRIBUTION} dataKey="value" nameKey="name"
                        outerRadius={80} innerRadius={45} paddingAngle={2}
                      >
                        {STATUS_DISTRIBUTION.map((_, i) => (
                          <Cell key={i} fill={PALETTE[i % PALETTE.length]} />
                        ))}
                      </Pie>
                      <Tooltip content={<ChartTooltip />} />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>
      </Tabs>
    </section>
  );
}

