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

import { useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import { z } from "zod"
import { motion } from "framer-motion"
import {
  Loader2,
  ChevronDown,
  ChevronUp,
  BrainCircuit,
  Info,
  Check,
} from "lucide-react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { DatePicker } from "@/components/ui/date-picker"
import { Stepper } from "@/components/ui/stepper"
import { CategoryMultiSelect } from "@/components/dashboard/CategoryMultiSelect"
import { Tooltip, TooltipTrigger, TooltipContent } from "@/components/ui/tooltip"
import { countries } from "@/lib/countries"
import {
  ComboboxRoot,
  ComboboxInput,
  ComboboxList,
  ComboboxItem,
  ComboboxItemIndicator,
  ComboboxPortal,
  ComboboxPositioner,
  ComboboxPopup,
  ComboboxEmpty,
  ComboboxFilter,
} from "@/components/ui/combobox"
import { useState, useEffect, useCallback, useMemo } from "react"
import { format, parseISO } from "date-fns"
import type { StartupFeatures } from "@/lib/types"

const formSchema = z
  .object({
    funding_total_usd: z
      .number({ error: "Enter a funding amount" })
      .min(0, "Must be ≥ 0")
      .max(10_000_000_000, "Must be ≤ $10B"),
    funding_rounds: z.coerce.number().int().min(1, "Minimum 1 round").max(20, "Must be ≤ 20"),
    country_code: z
      .string()
      .min(2, "Required")
      .max(3, "Select a country from the list")
      .transform((v) => v.toUpperCase()),
    category_list: z.string().min(1, "At least one category required"),
    founded_at: z.string().min(1, "Required"),
    state_code: z.string().optional().or(z.literal("")),
    region: z.string().optional().or(z.literal("")),
    first_funding_at: z.string().optional().or(z.literal("")),
    last_funding_at: z.string().optional().or(z.literal("")),
  })

type FormValues = z.infer<typeof formSchema>

interface PredictionFormProps {
  onSubmit: (data: StartupFeatures) => void
  loading: boolean
}

function dateToString(d: Date | undefined): string {
  if (!d || isNaN(d.getTime())) return ""
  return format(d, "yyyy-MM-dd")
}

function stringToDate(s: string | undefined): Date | undefined {
  if (!s) return undefined
  const d = parseISO(s)
  return isNaN(d.getTime()) ? undefined : d
}

const FIELD_TOOLTIPS: Record<string, string> = {
  funding_total_usd:
    "Total funding raised across all rounds in USD. E.g. $5,000,000 for a Series A startup.",
  funding_rounds:
    "Number of funding rounds completed. Most startups have 1–5 rounds. E.g. Seed=1, Series A=2.",
  country_code:
    "Country where the startup is headquartered. Influences market size and regulatory environment.",
  category_list:
    "Industry categories describing the startup's business. Select all that apply (e.g. Software, AI).",
  founded_at:
    "Date the startup was founded. Used to calculate company age and growth trajectory.",
  state_code:
    "State or region code (e.g. CA for California, NY for New York). Influences regional benchmarks.",
  region:
    "City or metropolitan region (e.g. San Francisco, New York). Used for geographic analysis.",
  first_funding_at:
    "Date of the first funding round. Used to calculate time-to-first-funding and velocity.",
  last_funding_at:
    "Date of the most recent funding round. Used to assess how recently the startup raised capital.",
}

function FormLabel({
  field,
  label,
  required = false,
}: {
  field: string
  label: string
  required?: boolean
}) {
  return (
    <Tooltip>
      <TooltipTrigger
        render={
          <Label
            htmlFor={field}
            className="flex items-center gap-1 cursor-help"
          >
            {label}
            {required && <span className="text-red-500">*</span>}
            <Info className="h-3 w-3 text-muted-foreground shrink-0" />
          </Label>
        }
      />
      <TooltipContent side="right" className="max-w-56">
        {FIELD_TOOLTIPS[field]}
      </TooltipContent>
    </Tooltip>
  )
}

export function PredictionForm({ onSubmit, loading }: PredictionFormProps) {
  const [showAdvanced, setShowAdvanced] = useState(false)
  const [fundingFocused, setFundingFocused] = useState(false)
  const [countryInput, setCountryInput] = useState("")
  const countryFilter = ComboboxFilter()

  const filteredCountries = useMemo(() => {
    if (!countryInput) return countries
    return countries.filter((c) =>
      countryFilter.contains(c, countryInput, (item) => item.name)
    )
  }, [countryInput, countryFilter])

  useEffect(() => {
    setShowAdvanced(localStorage.getItem("startup-iq-advanced") === "true")
  }, [])

  const toggleAdvanced = useCallback(() => {
    setShowAdvanced((prev) => {
      const next = !prev
      localStorage.setItem("startup-iq-advanced", String(next))
      return next
    })
  }, [])

  const {
    register,
    handleSubmit,
    setValue,
    watch,
    formState: { errors, touchedFields },
  } = useForm<FormValues>({
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    resolver: zodResolver(formSchema) as any,
    defaultValues: {
      funding_total_usd: undefined,
      funding_rounds: 1,
      country_code: "",
      category_list: "",
      founded_at: "",
      state_code: "",
      region: "",
      first_funding_at: "",
      last_funding_at: "",
    },
  })

  const countryCode = watch("country_code")
  const foundedDate = watch("founded_at")
  const firstFundingDate = watch("first_funding_at")
  const lastFundingDate = watch("last_funding_at")
  const fundingTotal = watch("funding_total_usd")
  const fundingRounds = watch("funding_rounds")
  const categoryList = watch("category_list")

  const onFormSubmit = (values: FormValues) => {
    const payload: StartupFeatures = {
      funding_total_usd: values.funding_total_usd,
      funding_rounds: values.funding_rounds,
      country_code: values.country_code,
      category_list: values.category_list,
      founded_at: values.founded_at,
    }
    if (values.state_code) payload.state_code = values.state_code
    if (values.region) payload.region = values.region
    if (values.first_funding_at) payload.first_funding_at = values.first_funding_at
    if (values.last_funding_at) payload.last_funding_at = values.last_funding_at
    onSubmit(payload)
  }

  return (
    <Card className="border-border/60 shadow-sm">
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-xl">
          <BrainCircuit className="h-5 w-5 text-primary" />
          Startup Intelligence Report
        </CardTitle>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit(onFormSubmit)} className="space-y-6">
          <div className="grid sm:grid-cols-2 gap-6">
            <div className="space-y-2">
              <FormLabel field="funding_total_usd" label="Funding Total (USD)" required />
              <div className="relative">
                <div className="pointer-events-none absolute inset-y-0 left-0 flex items-center pl-3 text-sm text-muted-foreground">
                  $
                </div>
                <Input
                  id="funding_total_usd"
                  type="text"
                  inputMode="numeric"
                  value={
                    fundingTotal
                      ? fundingFocused
                        ? String(fundingTotal)
                        : fundingTotal.toLocaleString("en-US")
                      : ""
                  }
                  onChange={(e) => {
                    const raw = e.target.value.replace(/[^0-9.]/g, "")
                    setValue(
                      "funding_total_usd",
                      // eslint-disable-next-line @typescript-eslint/no-explicit-any
                      raw ? Number(raw) : (undefined as any),
                      { shouldValidate: true },
                    )
                  }}
                  onFocus={() => setFundingFocused(true)}
                  onBlur={() => setFundingFocused(false)}
                  placeholder="0"
                  className={`pl-7 ${
                    touchedFields.funding_total_usd && !errors.funding_total_usd
                      ? "border-emerald-400 focus-visible:ring-emerald-400/40"
                      : ""
                  }`}
                />
                {touchedFields.funding_total_usd && !errors.funding_total_usd && (
                  <div className="pointer-events-none absolute inset-y-0 right-0 flex items-center pr-3">
                    <Check className="h-4 w-4 text-emerald-500" />
                  </div>
                )}
              </div>
              {errors.funding_total_usd && (
                <p className="text-xs text-red-500">{errors.funding_total_usd.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <FormLabel field="funding_rounds" label="Funding Rounds" required />
              <div className="relative">
                <Stepper
                  value={fundingRounds || 1}
                  onChange={(v) => setValue("funding_rounds", v, { shouldValidate: true })}
                  min={1}
                  max={20}
                  className={
                    touchedFields.funding_rounds && !errors.funding_rounds
                      ? "border-emerald-400"
                      : ""
                  }
                />
                {touchedFields.funding_rounds && !errors.funding_rounds && (
                  <div className="pointer-events-none absolute inset-y-0 right-0 flex items-center pr-3">
                    <Check className="h-4 w-4 text-emerald-500" />
                  </div>
                )}
              </div>
              {errors.funding_rounds && (
                <p className="text-xs text-red-500">{errors.funding_rounds.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <FormLabel field="country_code" label="Country" required />
              <div className="relative">
                <ComboboxRoot
                  value={countryCode}
                  onValueChange={(v) => setValue("country_code", (v as string) ?? "", { shouldValidate: true })}
                  onInputValueChange={(v) => setCountryInput(v)}
                  itemToStringLabel={(code) =>
                    countries.find((c) => c.code === code)?.name ?? code
                  }
                >
                  <ComboboxInput
                    placeholder="Search countries..."
                    className={`flex h-10 w-full rounded-md border bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 ${
                      touchedFields.country_code && !errors.country_code
                        ? "border-emerald-400 focus-visible:ring-emerald-400/40"
                        : "border-input"
                    }`}
                  />
                  <ComboboxPortal>
                    <ComboboxPositioner>
                      <ComboboxPopup className="min-w-[var(--anchor-width)]">
                        <ComboboxList>
                          {filteredCountries.length > 0 ? (
                            filteredCountries.map((c) => (
                              <ComboboxItem key={c.code} value={c.code}>
                                <ComboboxItemIndicator />
                                <span className="mr-2 text-base leading-none">{c.flag || "🏳"}</span>
                                <span className="flex-1 truncate">{c.name}</span>
                              </ComboboxItem>
                            ))
                          ) : (
                            <ComboboxEmpty>No countries found</ComboboxEmpty>
                          )}
                        </ComboboxList>
                      </ComboboxPopup>
                    </ComboboxPositioner>
                  </ComboboxPortal>
                </ComboboxRoot>
                {touchedFields.country_code && !errors.country_code && (
                  <div className="pointer-events-none absolute inset-y-0 right-0 flex items-center pr-3">
                    <Check className="h-4 w-4 text-emerald-500" />
                  </div>
                )}
              </div>
              {errors.country_code && (
                <p className="text-xs text-red-500">{errors.country_code.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <FormLabel field="category_list" label="Categories" required />
              <div className="relative">
                <CategoryMultiSelect
                  value={categoryList ? categoryList.split("|") : []}
                  onChange={(v) => setValue("category_list", v.join("|"), { shouldValidate: true })}
                />
                {touchedFields.category_list && !errors.category_list && (
                  <div className="pointer-events-none absolute top-0 right-0 flex items-start pt-2.5 pr-3">
                    <Check className="h-4 w-4 text-emerald-500" />
                  </div>
                )}
              </div>
              {errors.category_list && (
                <p className="text-xs text-red-500">{errors.category_list.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <FormLabel field="founded_at" label="Founded Date" required />
              <div className="relative">
                <DatePicker
                  value={stringToDate(foundedDate)}
                  onChange={(d) => setValue("founded_at", dateToString(d), { shouldValidate: true })}
                  placeholder="Select founded date"
                  fromDate={new Date(1980, 0, 1)}
                  toDate={new Date()}
                />
                {touchedFields.founded_at && !errors.founded_at && (
                  <div className="pointer-events-none absolute inset-y-0 right-0 flex items-center pr-3">
                    <Check className="h-4 w-4 text-emerald-500" />
                  </div>
                )}
              </div>
              {errors.founded_at && (
                <p className="text-xs text-red-500">{errors.founded_at.message}</p>
              )}
            </div>
          </div>

          <button
            type="button"
            onClick={toggleAdvanced}
            className="flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground transition-colors"
          >
            {showAdvanced ? (
              <ChevronUp className="h-3.5 w-3.5" />
            ) : (
              <ChevronDown className="h-3.5 w-3.5" />
            )}
            {showAdvanced ? "Hide" : "Show"} Advanced Information (Optional)
          </button>

          {showAdvanced && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: "auto" }}
              exit={{ opacity: 0, height: 0 }}
              className="grid sm:grid-cols-2 gap-6 pt-2"
            >
              <div className="space-y-2">
                <FormLabel field="state_code" label="State / Region Code" />
                <Input
                  id="state_code"
                  placeholder="e.g. CA"
                  {...register("state_code")}
                />
              </div>
              <div className="space-y-2">
                <FormLabel field="region" label="City / Region" />
                <Input
                  id="region"
                  placeholder="e.g. San Francisco"
                  {...register("region")}
                />
              </div>
              <div className="space-y-2">
                <FormLabel field="first_funding_at" label="First Funding Date" />
                <DatePicker
                  value={stringToDate(firstFundingDate)}
                  onChange={(d) => setValue("first_funding_at", dateToString(d), { shouldValidate: true })}
                  placeholder="Select first funding date"
                  fromDate={stringToDate(foundedDate) || new Date(1980, 0, 1)}
                  toDate={new Date()}
                />
                {errors.first_funding_at && (
                  <p className="text-xs text-red-500">
                    {errors.first_funding_at.message}
                  </p>
                )}
              </div>
              <div className="space-y-2">
                <FormLabel field="last_funding_at" label="Last Funding Date" />
                <DatePicker
                  value={stringToDate(lastFundingDate)}
                  onChange={(d) => setValue("last_funding_at", dateToString(d), { shouldValidate: true })}
                  placeholder="Select last funding date"
                  fromDate={stringToDate(firstFundingDate) || stringToDate(foundedDate) || new Date(1980, 0, 1)}
                  toDate={new Date()}
                />
                {errors.last_funding_at && (
                  <p className="text-xs text-red-500">
                    {errors.last_funding_at.message}
                  </p>
                )}
              </div>
            </motion.div>
          )}

          <Button type="submit" className="w-full" disabled={loading} size="lg">
            {loading ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                Analyzing...
              </>
            ) : (
              "Generate Intelligence Report"
            )}
          </Button>
        </form>
      </CardContent>
    </Card>
  )
}

