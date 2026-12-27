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

import Link from "next/link";
import Image from "next/image";
import { useState } from "react";
import { ExternalLink, Globe, Code2 } from "lucide-react";

const footerLinks = [
  {
    title: "Product",
    links: [
      { label: "Features", href: "/features" },
      { label: "Dashboard", href: "/dashboard" },
      { label: "Model", href: "/model" },
    ],
  },
  {
    title: "Resources",
    links: [
      { label: "API Docs", href: "/api-docs" },
      { label: "History", href: "/history" },
      { label: "Tuning History", href: "/tuning-history" },
    ],
  },
  {
    title: "Company",
    links: [
      { label: "About", href: "/about" },
      { label: "Developers", href: "/developers" },
    ],
  },
];

export function Footer() {
  const [year] = useState(() => new Date().getFullYear());
  return (
    <footer className="border-t border-border/40 bg-muted/30">
      <div className="container mx-auto px-4 py-12">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
          <div className="col-span-2 md:col-span-1">
            <Link href="/" className="flex items-center gap-2 mb-4">
              <Image
                src="/images/StartupIQ-Light.webp"
                alt="StartupIQ"
                width={24}
                height={24}
                className="dark:hidden"
              />
              <Image
                src="/images/StartupIQ-Dark.webp"
                alt="StartupIQ"
                width={24}
                height={24}
                className="hidden dark:block"
              />
              <span className="font-bold text-lg">StartupIQ</span>
            </Link>
            <p className="text-sm text-muted-foreground max-w-xs">
              Production-grade machine learning for explainable startup success
              prediction. Make model-driven investment decisions with transparent
              SHAP reasoning.
            </p>
            <div className="flex gap-3 mt-4">
              <a href="https://github.com/PawanSimha" target="_blank" rel="noopener noreferrer" className="text-muted-foreground hover:text-foreground transition-colors" aria-label="GitHub">
                <Code2 className="h-4 w-4" />
              </a>
              <a href="https://www.linkedin.com/in/pawansimha/" target="_blank" rel="noopener noreferrer" className="text-muted-foreground hover:text-foreground transition-colors" aria-label="LinkedIn">
                <ExternalLink className="h-4 w-4" />
              </a>
              <a href="https://portfolio-pawansimha.vercel.app" target="_blank" rel="noopener noreferrer" className="text-muted-foreground hover:text-foreground transition-colors" aria-label="Portfolio">
                <Globe className="h-4 w-4" />
              </a>
            </div>
          </div>
          {footerLinks.map((group) => (
            <div key={group.title}>
              <h4 className="font-semibold text-sm mb-3">{group.title}</h4>
              <ul className="space-y-2">
                {group.links.map((link) => (
                  <li key={link.label}>
                    <Link
                      href={link.href}
                      className="text-sm text-muted-foreground hover:text-foreground transition-colors"
                    >
                      {link.label}
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
        <div className="border-t border-border/40 mt-8 pt-6 text-center text-xs text-muted-foreground">
          &copy; {year} StartupIQ. All rights reserved.
        </div>
      </div>
    </footer>
  );
}
