"use client"

import React, { useState } from "react"
import { PDFDownloadLink } from "@react-pdf/renderer"
import { ReportPDF } from "./ReportPDF"
import { Button } from "@/components/ui/button"
import { FileDown } from "lucide-react"
import type { IntelligenceResponse, StartupFeatures } from "@/lib/types"

interface ReportDownloadButtonProps {
  result: IntelligenceResponse
  input: StartupFeatures
  label?: string
}

function ReportDownloadButton({
  result,
  input,
  label = "Download Intelligence Report",
}: ReportDownloadButtonProps) {
  const [timestamp] = useState(() => Date.now())
  return (
    <PDFDownloadLink
      document={<ReportPDF result={result} input={input} />}
      fileName={`startupiq-report-${input.founded_at || timestamp}.pdf`}
    >
      {({ loading }) => (
        <Button disabled={loading} className="w-full" size="lg">
          <FileDown className="mr-2 h-4 w-4" />
          {loading ? "Generating PDF..." : label}
        </Button>
      )}
    </PDFDownloadLink>
  )
}

export { ReportDownloadButton }
