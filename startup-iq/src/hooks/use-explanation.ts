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
import { api, ApiError } from "@/lib/api-client";
import type { ExplainResponse, StartupFeatures } from "@/lib/types";

export function useExplanation() {
  const [explainResult, setExplainResult] = useState<ExplainResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const explain = async (data: StartupFeatures) => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.explain(data);
      setExplainResult(res);
      return res;
    } catch (e) {
      if (e instanceof ApiError) {
        setError(e.detail);
      } else {
        setError("Failed to connect to the server. Please try again.");
      }
      return null;
    } finally {
      setLoading(false);
    }
  };

  return { explainResult, loading, error, explain };
}
