import React from "react"
import {
  Document,
  Page,
  View,
  Text,
  StyleSheet,
} from "@react-pdf/renderer"
import type { IntelligenceResponse, StartupFeatures } from "@/lib/types"

const brand = {
  primary: "#1a365d",
  primaryLight: "#2b6cb0",
  accent: "#3182ce",
  success: "#38a169",
  warning: "#d69e2e",
  danger: "#e53e3e",
  background: "#f7fafc",
  surface: "#ffffff",
  text: "#1a202c",
  textMuted: "#718096",
  border: "#e2e8f0",
}

const styles = StyleSheet.create({
  page: {
    padding: 50,
    paddingTop: 80,
    paddingBottom: 60,
    fontFamily: "Helvetica",
    fontSize: 10,
    color: brand.text,
    backgroundColor: brand.surface,
  },
  header: {
    position: "absolute",
    top: 0,
    left: 0,
    right: 0,
    height: 60,
    backgroundColor: brand.primary,
    flexDirection: "row",
    alignItems: "center",
    paddingHorizontal: 50,
  },
  headerTitle: {
    color: "#ffffff",
    fontSize: 18,
    fontWeight: "bold",
  },
  headerSubtitle: {
    color: "#bee3f8",
    fontSize: 9,
    marginLeft: "auto",
  },
  footer: {
    position: "absolute",
    bottom: 0,
    left: 0,
    right: 0,
    height: 40,
    backgroundColor: brand.background,
    borderTopWidth: 1,
    borderTopColor: brand.border,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    paddingHorizontal: 50,
  },
  footerText: {
    color: brand.textMuted,
    fontSize: 8,
  },
  pageNumber: {
    position: "absolute",
    bottom: 12,
    right: 50,
    color: brand.textMuted,
    fontSize: 8,
  },
  sectionHeading: {
    fontSize: 14,
    fontWeight: "bold",
    color: brand.primary,
    borderBottomWidth: 2,
    borderBottomColor: brand.accent,
    paddingBottom: 4,
    marginBottom: 12,
    marginTop: 8,
  },
  subsectionHeading: {
    fontSize: 12,
    fontWeight: "bold",
    color: brand.primaryLight,
    marginBottom: 6,
    marginTop: 10,
  },
  body: {
    fontSize: 10,
    lineHeight: 1.6,
    marginBottom: 8,
  },
  metricRow: {
    flexDirection: "row",
    gap: 12,
    marginBottom: 12,
  },
  card: {
    backgroundColor: brand.background,
    borderRadius: 4,
    padding: 12,
    flex: 1,
    borderWidth: 1,
    borderColor: brand.border,
  },
  cardTitle: {
    fontSize: 9,
    color: brand.textMuted,
    textTransform: "uppercase",
    letterSpacing: 1,
    marginBottom: 4,
  },
  cardValue: {
    fontSize: 18,
    fontWeight: "bold",
    color: brand.primary,
  },
  cardValueSuccess: {
    fontSize: 18,
    fontWeight: "bold",
    color: brand.success,
  },
  cardValueDanger: {
    fontSize: 18,
    fontWeight: "bold",
    color: brand.danger,
  },
  divider: {
    borderBottomWidth: 1,
    borderBottomColor: brand.border,
    marginVertical: 10,
  },
  factorItem: {
    flexDirection: "row",
    alignItems: "flex-start",
    marginBottom: 6,
    paddingLeft: 8,
  },
  factorBullet: {
    width: 6,
    height: 6,
    borderRadius: 3,
    marginTop: 4,
    marginRight: 8,
  },
  factorText: {
    fontSize: 10,
    lineHeight: 1.5,
    flex: 1,
  },
  recommendationItem: {
    flexDirection: "row",
    alignItems: "flex-start",
    marginBottom: 8,
    padding: 8,
    backgroundColor: brand.background,
    borderRadius: 4,
  },
  recNumber: {
    width: 18,
    height: 18,
    borderRadius: 9,
    backgroundColor: brand.accent,
    color: "#ffffff",
    fontSize: 9,
    fontWeight: "bold",
    textAlign: "center",
    lineHeight: 18,
    marginRight: 8,
  },
  recText: {
    fontSize: 10,
    lineHeight: 1.5,
    flex: 1,
  },
  gaugeContainer: {
    alignItems: "center",
    marginVertical: 10,
  },
  gaugeBar: {
    width: "100%",
    height: 20,
    backgroundColor: brand.border,
    borderRadius: 10,
    overflow: "hidden",
    marginBottom: 4,
  },
  gaugeFill: {
    height: "100%",
    borderRadius: 10,
  },
  gaugeLabel: {
    fontSize: 9,
    color: brand.textMuted,
    textAlign: "center",
  },
  inputSummary: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: 8,
    marginBottom: 12,
  },
  inputChip: {
    backgroundColor: brand.background,
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 4,
    fontSize: 8,
    color: brand.textMuted,
  },
})

interface ReportPDFProps {
  result: IntelligenceResponse
  input: StartupFeatures
}

function GaugeBar({ value, color }: { value: number; color: string }) {
  return (
    <View style={styles.gaugeContainer}>
      <View style={styles.gaugeBar}>
        <View style={[styles.gaugeFill, { width: `${value}%`, backgroundColor: color }]} />
      </View>
      <Text style={styles.gaugeLabel}>{value.toFixed(1)}%</Text>
    </View>
  )
}

function ReportPDF({ result, input }: ReportPDFProps) {
  const isSuccessful = result.predicted_outcome === "Likely Successful"
  const probabilityColor = isSuccessful ? brand.success : brand.danger

  return (
    <Document
      title="StartupIQ Intelligence Report"
      author="StartupIQ"
      subject="Startup Success Prediction Report"
      keywords="startup, success, prediction, AI, intelligence"
      language="en"
    >
      <Page size="A4" style={styles.page}>
        <View style={styles.header} fixed>
          <Text style={styles.headerTitle}>StartupIQ</Text>
          <Text style={styles.headerSubtitle}>Intelligence Report</Text>
        </View>

        <View style={styles.footer} fixed>
          <Text style={styles.footerText}>Confidential — Generated by StartupIQ</Text>
          <Text style={styles.footerText}>startupiq.io</Text>
        </View>

        <Text
          style={styles.pageNumber}
          render={({ pageNumber, totalPages }) => `Page ${pageNumber} of ${totalPages}`}
          fixed
        />

        <Text style={styles.sectionHeading}>Executive Summary</Text>

        <View style={styles.inputSummary}>
          <Text style={styles.inputChip}>{input.category_list.split("|")[0]}</Text>
          <Text style={styles.inputChip}>{input.country_code}</Text>
          <Text style={styles.inputChip}>Founded {input.founded_at}</Text>
          <Text style={styles.inputChip}>{input.funding_rounds} rounds</Text>
          <Text style={styles.inputChip}>
            ${(input.funding_total_usd / 1_000_000).toFixed(1)}M
          </Text>
        </View>

        <View style={styles.metricRow}>
          <View style={styles.card}>
            <Text style={styles.cardTitle}>Outcome</Text>
            <Text style={isSuccessful ? styles.cardValueSuccess : styles.cardValueDanger}>
              {result.predicted_outcome}
            </Text>
          </View>
          <View style={styles.card}>
            <Text style={styles.cardTitle}>Confidence</Text>
            <Text style={styles.cardValue}>{result.confidence}</Text>
          </View>
          <View style={styles.card}>
            <Text style={styles.cardTitle}>Model</Text>
            <Text style={[styles.cardValue, { fontSize: 14 }]}>{result.model_name}</Text>
          </View>
        </View>

        <View style={styles.metricRow}>
          <View style={styles.card}>
            <Text style={styles.cardTitle}>Success Probability</Text>
            <Text style={[styles.cardValue, { color: probabilityColor }]}>
              {result.success_probability.toFixed(1)}%
            </Text>
            <GaugeBar value={result.success_probability} color={probabilityColor} />
          </View>
          <View style={styles.card}>
            <Text style={styles.cardTitle}>Health Score</Text>
            <Text style={[styles.cardValue, { color: brand.success }]}>
              {result.startup_health_score.toFixed(0)}%
            </Text>
            <GaugeBar value={result.startup_health_score} color={brand.success} />
          </View>
          <View style={styles.card}>
            <Text style={styles.cardTitle}>Risk Score</Text>
            <Text style={[styles.cardValue, { color: brand.danger }]}>
              {result.investor_risk_score.toFixed(0)}%
            </Text>
            <GaugeBar value={result.investor_risk_score} color={brand.danger} />
          </View>
        </View>

        <View style={styles.divider} />

        <Text style={styles.sectionHeading}>Top Factors</Text>

        <View style={styles.metricRow}>
          <View style={{ flex: 1 }}>
            <Text style={styles.subsectionHeading}>Positive Factors</Text>
            {result.top_positive_factors.length > 0 ? (
              result.top_positive_factors.map((f, i) => (
                <View key={i} style={styles.factorItem}>
                  <View style={[styles.factorBullet, { backgroundColor: brand.success }]} />
                  <Text style={styles.factorText}>{f}</Text>
                </View>
              ))
            ) : (
              <Text style={styles.body}>No strong positive signals</Text>
            )}
          </View>
          <View style={{ flex: 1 }}>
            <Text style={styles.subsectionHeading}>Risk Factors</Text>
            {result.top_risk_factors.length > 0 ? (
              result.top_risk_factors.map((f, i) => (
                <View key={i} style={styles.factorItem}>
                  <View style={[styles.factorBullet, { backgroundColor: brand.danger }]} />
                  <Text style={styles.factorText}>{f}</Text>
                </View>
              ))
            ) : (
              <Text style={styles.body}>No significant risk factors</Text>
            )}
          </View>
        </View>

        <View break>
          <Text style={styles.sectionHeading}>Assessment</Text>

          <View style={styles.card}>
            <Text style={styles.subsectionHeading}>Industry Benchmark</Text>
            <Text style={styles.body}>{result.industry_benchmark}</Text>
          </View>

          <View style={[styles.card, { marginTop: 8 }]}>
            <Text style={styles.subsectionHeading}>Funding Assessment</Text>
            <Text style={styles.body}>{result.funding_assessment}</Text>
          </View>

          <View style={styles.divider} />

          <Text style={styles.sectionHeading}>Recommendations</Text>
          {result.recommendations.length > 0 ? (
            result.recommendations.map((rec, i) => (
              <View key={i} style={styles.recommendationItem}>
                <Text style={styles.recNumber}>{i + 1}</Text>
                <Text style={styles.recText}>{rec}</Text>
              </View>
            ))
          ) : (
            <Text style={styles.body}>No recommendations available</Text>
          )}
        </View>
      </Page>
    </Document>
  )
}

export { ReportPDF }
