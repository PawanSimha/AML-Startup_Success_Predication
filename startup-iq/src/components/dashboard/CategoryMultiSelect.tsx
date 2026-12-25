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

import * as React from "react"
import categoriesData from "@/data/categories.json"
import {
  ComboboxRoot,
  ComboboxInput,
  ComboboxList,
  ComboboxItem,
  ComboboxItemIndicator,
  ComboboxPortal,
  ComboboxPositioner,
  ComboboxPopup,
  ComboboxChips,
  ComboboxChip,
  ComboboxChipRemove,
  ComboboxEmpty,
  ComboboxFilter,
} from "@/components/ui/combobox"
import { cn } from "@/lib/utils"

interface CategoryMultiSelectProps {
  value: string[]
  onChange: (value: string[]) => void
  disabled?: boolean
  placeholder?: string
}

function CategoryMultiSelect({
  value,
  onChange,
  disabled = false,
  placeholder = "Search categories...",
}: CategoryMultiSelectProps) {
  const filter = ComboboxFilter()

  const itemToString = React.useCallback((item: string) => item, [])

  const [inputValue, setInputValue] = React.useState("")

  const filteredCategories = React.useMemo(() => {
    if (!inputValue) return categoriesData
    return categoriesData.filter((cat: string) =>
      filter.contains(cat, inputValue, itemToString)
    )
  }, [inputValue, filter, itemToString])

  const handleValueChange = React.useCallback(
    (newValue: string[] | string | null) => {
      if (Array.isArray(newValue)) {
        onChange(newValue)
      }
    },
    [onChange]
  )

  const handleInputValueChange = React.useCallback(
    (newInputValue: string) => {
      setInputValue(newInputValue)
    },
    []
  )

  return (
    <ComboboxRoot
      multiple
      value={value}
      onValueChange={handleValueChange}
      onInputValueChange={handleInputValueChange}
      disabled={disabled}
    >
      <div
        className={cn(
          "flex min-h-10 w-full flex-wrap items-center gap-1 rounded-md border border-input bg-background px-3 py-1 text-sm ring-offset-background focus-within:ring-2 focus-within:ring-ring focus-within:ring-offset-2",
          disabled && "cursor-not-allowed opacity-50"
        )}
      >
        {value.length > 0 && (
          <ComboboxChips>
            {value.map((cat) => (
              <ComboboxChip key={cat}>
                {cat}
                <ComboboxChipRemove />
              </ComboboxChip>
            ))}
          </ComboboxChips>
        )}
        <ComboboxInput placeholder={value.length > 0 ? "Add more..." : placeholder} className="flex-1 border-0 p-0 ring-0 focus-visible:ring-0 min-w-[120px] h-8" />
      </div>
      <ComboboxPortal>
        <ComboboxPositioner>
          <ComboboxPopup>
            <ComboboxList>
              {filteredCategories.length > 0 ? (
                filteredCategories.map((cat: string) => (
                  <ComboboxItem key={cat} value={cat}>
                    <ComboboxItemIndicator />
                    {cat}
                  </ComboboxItem>
                ))
              ) : (
                <ComboboxEmpty>No categories found</ComboboxEmpty>
              )}
            </ComboboxList>
          </ComboboxPopup>
        </ComboboxPositioner>
      </ComboboxPortal>
    </ComboboxRoot>
  )
}

export { CategoryMultiSelect }

