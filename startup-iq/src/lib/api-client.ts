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

import type {
  ExplainResponse,
  HealthResponse,
  IntelligenceResponse,
  StartupFeatures,
  VersionResponse,
} from "@/lib/types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

class ApiError extends Error {
  constructor(
    public status: number,
    public detail: string,
    public errors?: Record<string, string[]>,
  ) {
    super(detail);
    this.name = "ApiError";
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const url = `${API_BASE}${path}`;
  const res = await fetch(url, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...init?.headers,
    },
  });
  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    let fieldErrors: Record<string, string[]> | undefined;
    try {
      const body = await res.json();
      detail = body.detail || detail;
      if (body.errors) {
        fieldErrors = body.errors.reduce(
          (acc: Record<string, string[]>, e: { field: string; msg: string }) => {
            (acc[e.field] ||= []).push(e.msg);
            return acc;
          },
          {},
        );
      }
    } catch {}
    throw new ApiError(res.status, detail, fieldErrors);
  }
  return res.json() as Promise<T>;
}

export const api = {
  health: () => request<HealthResponse>("/health"),
  healthLive: () => request<{ status: string }>("/health/live"),
  healthReady: () => request<{ status: string; model: string }>("/health/ready"),
  version: () => request<VersionResponse>("/version"),
  predict: (data: StartupFeatures) =>
    request<IntelligenceResponse>("/predict", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  explain: (data: StartupFeatures) =>
    request<ExplainResponse>("/explain", {
      method: "POST",
      body: JSON.stringify(data),
    }),
};

export { ApiError };
