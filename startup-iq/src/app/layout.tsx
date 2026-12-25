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

import type { Metadata, Viewport } from "next";
import Script from "next/script";
import { Geist_Mono, Inter } from "next/font/google";
import { Toaster } from "@/components/ui/sonner";
import { TooltipProvider } from "@/components/ui/tooltip";
import { Navbar } from "@/components/layout/Navbar";
import { Footer } from "@/components/layout/Footer";
import "./globals.css";

const inter = Inter({ subsets: ["latin"], variable: "--font-sans" });
const geistMono = Geist_Mono({
  subsets: ["latin"],
  variable: "--font-geist-mono",
});

const jsonLd = {
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "SoftwareApplication",
      name: "StartupIQ",
      applicationCategory: "BusinessApplication",
      operatingSystem: "Web",
      description:
        "Advanced machine learning system for explainable startup success prediction. Tuned XGBoost (0.8335 ROC-AUC), Optuna HPO, 5-fold cross-validation, MLflow tracking, and SHAP feature attribution.",
      url: "https://startupiq.vercel.app",
      author: {
        "@type": "Person",
        name: "Pawan Simha R",
        url: "https://github.com/PawanSimha",
      },
      offers: {
        "@type": "Offer",
        price: "0",
        priceCurrency: "USD",
      },
      license: "https://www.gnu.org/licenses/gpl-3.0.html",
    },
    {
      "@type": "WebApplication",
      name: "StartupIQ Dashboard",
      url: "https://startupiq.vercel.app/dashboard",
      applicationCategory: "BusinessApplication",
      browserRequirements: "Requires JavaScript. Modern browser required.",
    },
    {
      "@type": "Organization",
      name: "StartupIQ",
      url: "https://startupiq.vercel.app",
      logo: "https://startupiq.vercel.app/images/StartupIQ-Light.webp",
      founder: {
        "@type": "Person",
        name: "Pawan Simha R",
        url: "https://github.com/PawanSimha",
      },
      sameAs: [
        "https://github.com/PawanSimha",
        "https://www.linkedin.com/in/pawansimha/",
      ],
    },
    {
      "@type": "Person",
      name: "Pawan Simha R",
      url: "https://github.com/PawanSimha",
      jobTitle: "AI & Machine Learning Engineer",
      knowsAbout: [
        "Machine Learning",
        "MLOps",
        "Startup Success Prediction",
        "XGBoost",
        "SHAP",
        "Optuna",
        "MLflow",
        "FastAPI",
        "Next.js",
      ],
      sameAs: [
        "https://github.com/PawanSimha",
        "https://www.linkedin.com/in/pawansimha/",
      ],
    },
    {
      "@type": "WebSite",
      name: "StartupIQ",
      url: "https://startupiq.vercel.app",
    },
  ],
};

export const metadata: Metadata = {
  title: {
    default: "StartupIQ - Advanced ML Startup Success Prediction",
    template: "%s | StartupIQ",
  },
  description:
    "Advanced machine learning system for explainable startup success prediction. Tuned XGBoost, Optuna HPO, 5-fold CV, MLflow, and SHAP feature attribution for transparent, actionable intelligence.",
  keywords: [
    "startup",
    "prediction",
    "machine learning",
    "MLOps",
    "explainable AI",
    "success",
    "venture capital",
    "startup success prediction",
    "SHAP explainability",
    "XGBoost",
    "Optuna",
    "MLflow",
  ],
  authors: [{ name: "Pawan Simha R", url: "https://github.com/PawanSimha" }],
  creator: "Pawan Simha R",
  publisher: "Pawan Simha R",
  metadataBase: new URL("https://startupiq.vercel.app"),
  icons: {
    icon: [
      { url: "/images/StartupIQ-Light.ico", media: "(prefers-color-scheme: light)" },
      { url: "/images/StartupIQ-Dark.ico", media: "(prefers-color-scheme: dark)" },
    ],
    shortcut: "/images/StartupIQ-Light.ico",
    apple: [
      { url: "/images/StartupIQ-Light.png", media: "(prefers-color-scheme: light)" },
      { url: "/images/StartupIQ-Dark.png", media: "(prefers-color-scheme: dark)" },
    ],
  },
  manifest: "/manifest.json",
  openGraph: {
    type: "website",
    locale: "en_US",
    url: "https://startupiq.vercel.app",
    siteName: "StartupIQ",
    title: "StartupIQ - Advanced ML Startup Success Prediction",
    description:
      "Advanced machine learning system for explainable startup success prediction. Tuned XGBoost, Optuna HPO, 5-fold CV, MLflow, and SHAP feature attribution.",
    images: [
      {
        url: "/images/StartupIQ-Light.webp",
        width: 1200,
        height: 630,
        alt: "StartupIQ - Advanced ML Startup Success Prediction",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: "StartupIQ - Advanced ML Startup Success Prediction",
    description:
      "Advanced machine learning system for explainable startup success prediction. Tuned XGBoost, Optuna HPO, 5-fold CV, MLflow, and SHAP feature attribution.",
    images: ["/images/StartupIQ-Light.webp"],
    creator: "@PawanSimha",
  },
  robots: {
    index: true,
    follow: true,
  },
};

export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#ffffff" },
    { media: "(prefers-color-scheme: dark)", color: "#0f172a" },
  ],
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className={`${inter.variable} ${geistMono.variable} font-sans antialiased`}>
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
        />
        <Script id="theme-init" strategy="beforeInteractive">
          {`try{let t=localStorage.getItem("startupiq-theme");if(!t)t=window.matchMedia("(prefers-color-scheme:dark)").matches?"dark":"light";if(t==="dark")document.documentElement.classList.add("dark");let f=document.querySelector('link[rel="icon"]');if(f)f.href=t==="dark"?"/images/StartupIQ-Dark.ico":"/images/StartupIQ-Light.ico"}catch(e){}`}
        </Script>
        <TooltipProvider>
          <div className="flex min-h-screen flex-col">
            <Navbar />
            <main className="flex-1">{children}</main>
            <Footer />
          </div>
          <Toaster position="top-right" />
        </TooltipProvider>
      </body>
    </html>
  );
}
