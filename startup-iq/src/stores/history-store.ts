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

import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { IntelligenceResponse, PredictionRecord, StartupFeatures } from "@/lib/types";

function generateId() {
  return crypto.randomUUID?.() ?? Date.now().toString(36) + Math.random().toString(36).slice(2, 9);
}

interface HistoryState {
  records: PredictionRecord[];
  addRecord: (
    input: StartupFeatures,
    result: IntelligenceResponse,
    shapValues?: Record<string, number>,
  ) => string;
  deleteRecord: (id: string) => void;
  clearHistory: () => void;
}

export const useHistoryStore = create<HistoryState>()(
  persist(
    (set) => ({
      records: [],
      addRecord: (input, result, shapValues) => {
        const id = generateId();
        const record: PredictionRecord = { id, timestamp: Date.now(), input, result, shapValues };
        set((state) => ({ records: [record, ...state.records].slice(0, 100) }));
        return id;
      },
      deleteRecord: (id) =>
        set((state) => ({ records: state.records.filter((r) => r.id !== id) })),
      clearHistory: () => set({ records: [] }),
    }),
    { name: "startup-iq-history" },
  ),
);
