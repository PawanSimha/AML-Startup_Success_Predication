"use client"

import { motion } from "framer-motion"
import { HelpCircle } from "lucide-react"
import {
  Accordion,
  AccordionItem,
  AccordionTrigger,
  AccordionContent,
} from "@/components/ui/accordion"

const faqs = [
  {
    q: "What is StartupIQ and how does it work?",
    a: "StartupIQ is an advanced machine learning system that predicts startup success from historical outcomes. It combines a 9-feature engineering pipeline with an XGBoost classifier trained on 13K+ examples. Every prediction is paired with SHAP explainability to show exactly which factors drove the result.",
  },
  {
    q: "What machine learning techniques power StartupIQ?",
    a: "StartupIQ runs an end-to-end ML lifecycle: a 15-feature model matrix built with 9 engineered features and majority-vote selection across 5 techniques, a benchmark of 6 model families (Logistic Regression, Decision Tree, Random Forest, XGBoost, LightGBM, CatBoost), Optuna hyperparameter optimization with RandomizedSearchCV fallback, 5-fold stratified cross-validation, MLflow experiment tracking, and auto-routed SHAP Tree/Linear/Kernel explainers.",
  },
  {
    q: "What information is required to generate a startup prediction?",
    a: "Three fields are required: Funding Total (USD), Funding Rounds, and Country. The Founded Date and Industry Categories are also required. Optional fields include State/Region, City, First Funding Date, and Last Funding Date for more precise analysis.",
  },
  {
    q: "How accurate are the predictions made by StartupIQ?",
    a: "The production XGBoost model achieves 74.05% accuracy with a ROC-AUC of 0.8146 on the held-out test split, meaning it ranks a random positive higher than a random negative about 81% of the time. Predictions include a confidence label (High/Medium/Low) so you can gauge reliability.",
  },
  {
    q: "What do the Startup Health Score and Investor Risk Score represent?",
    a: "The Health Score (0–100) assesses overall startup viability based on funding efficiency, growth velocity, and market positioning. The Risk Score (0–100) calibrates investment risk — higher scores indicate more caution is warranted. Both are color-coded green/amber/red.",
  },
  {
    q: "What is SHAP explainability and why is it included in the report?",
    a: "SHAP (SHapley Additive exPlanations) decomposes each prediction into per-feature contributions — showing exactly why the model made its decision. A center-axis SHAP attribution panel visualizes which factors increased (green) or decreased (red) the predicted probability.",
  },
  {
    q: "Can I download or share the generated Startup Intelligence Report?",
    a: "Yes. Each report can be downloaded as PDF via the Report Download button. You can also share the report URL — predictions are saved to local storage and accessible at a unique /dashboard/[id] permalink.",
  },
  {
    q: "Does StartupIQ guarantee the future success or failure of a startup?",
    a: "No. StartupIQ is an analytical tool, not a crystal ball. Predictions are probabilistic assessments based on historical patterns. All outputs include confidence scores and explanations to help you make your own informed decisions. Past performance does not guarantee future results.",
  },
]

export function FAQSection() {
  return (
    <section className="border-t border-border/40 px-4 py-16 md:py-20">
      <div className="container mx-auto max-w-3xl">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5 }}
          className="text-center mb-10"
        >
          <div className="inline-flex items-center justify-center h-10 w-10 rounded-xl bg-primary/10 mb-4">
            <HelpCircle className="h-5 w-5 text-primary" />
          </div>
          <h2 className="text-2xl md:text-3xl font-bold tracking-tight">
            Frequently Asked Questions
          </h2>
          <p className="text-muted-foreground mt-2">
            Everything you need to know about StartupIQ.
          </p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5, delay: 0.1 }}
        >
          <Accordion defaultValue={["0"]}>
            {faqs.map((faq, i) => (
              <AccordionItem key={i} value={String(i)} className="py-1">
                <AccordionTrigger className="text-base py-3">
                  {faq.q}
                </AccordionTrigger>
                <AccordionContent>
                  <p className="text-muted-foreground leading-relaxed">
                    {faq.a}
                  </p>
                </AccordionContent>
              </AccordionItem>
            ))}
          </Accordion>
        </motion.div>
      </div>
    </section>
  )
}
