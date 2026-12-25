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
import { usePathname } from "next/navigation";
import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Menu, X, Activity, Code2, Sun, Moon } from "lucide-react";
import { cn } from "@/lib/utils";
import { useHealth } from "@/hooks/use-health";

const navLinks = [
  { href: "/", label: "Home" },
  { href: "/features", label: "Features" },
  { href: "/insights", label: "ML Diagnostics" },
  { href: "/dashboard", label: "Dashboard" },
  { href: "/model", label: "Model" },
  { href: "/tuning-history", label: "Tuning History" },
  { href: "/api-docs", label: "API" },
];

export function Navbar() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);
  const [theme, setTheme] = useState<"light" | "dark">("light");
  const { health } = useHealth(30000);

  useEffect(() => {
    queueMicrotask(() => {
      setTheme(document.documentElement.classList.contains("dark") ? "dark" : "light");
    });
  }, []);

  const toggleTheme = () => {
    const next = theme === "dark" ? "light" : "dark";
    setTheme(next);
    localStorage.setItem("startupiq-theme", next);
    document.documentElement.classList.toggle("dark", next === "dark");
    const favicon = document.querySelector('link[rel="icon"]');
    if (favicon) favicon.setAttribute("href", next === "dark" ? "/images/StartupIQ-Dark.ico" : "/images/StartupIQ-Light.ico");
  };

  return (
    <header className="sticky top-0 z-50 w-full border-b border-border/40 bg-background/80 backdrop-blur-xl supports-[backdrop-filter]:bg-background/60">
      <div className="container mx-auto flex h-16 items-center justify-between px-4">
        <Link href="/" className="flex items-center gap-2 group">
          <Image
            src="/images/StartupIQ-Light.webp"
            alt="StartupIQ"
            width={28}
            height={28}
            className="dark:hidden"
            priority
          />
          <Image
            src="/images/StartupIQ-Dark.webp"
            alt="StartupIQ"
            width={28}
            height={28}
            className="hidden dark:block"
            priority
          />
          <span className="font-bold text-lg tracking-tight">StartupIQ</span>
        </Link>

        <nav className="hidden md:flex items-center gap-6">
          {navLinks.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className={cn(
                "text-sm font-medium transition-colors hover:text-primary",
                pathname === link.href
                  ? "text-primary"
                  : "text-muted-foreground",
              )}
            >
              {link.label}
            </Link>
          ))}
        </nav>

        <div className="flex items-center gap-3">
          <div className="hidden md:flex items-center gap-2 text-xs text-muted-foreground">
            <span
              className={cn(
                "inline-block h-2 w-2 rounded-full",
                health?.model_loaded ? "bg-emerald-500" : "bg-red-500",
              )}
            />
            {health?.model_loaded ? "Online" : "Offline"}
          </div>
          <button
            onClick={toggleTheme}
            className="hidden md:inline-flex items-center justify-center rounded-lg border border-border bg-background hover:bg-muted hover:text-foreground h-7 w-7 text-[0.8rem] transition-all"
            aria-label="Toggle theme"
          >
            {theme === "dark" ? <Sun className="h-3.5 w-3.5" /> : <Moon className="h-3.5 w-3.5" />}
          </button>
          <Link
            href="/developers"
            className="hidden md:inline-flex items-center justify-center rounded-lg border border-border bg-background hover:bg-muted hover:text-foreground h-7 gap-1 px-2.5 text-[0.8rem] font-medium whitespace-nowrap transition-all"
          >
            <Code2 className="mr-1.5 h-3.5 w-3.5" />
            Dev
          </Link>
          <Link
            href="/dashboard"
            className="inline-flex items-center justify-center rounded-lg bg-primary text-primary-foreground hover:bg-primary/80 h-7 gap-1 px-2.5 text-[0.8rem] font-medium whitespace-nowrap transition-all"
          >
            <Activity className="mr-1.5 h-3.5 w-3.5" />
            Predict
          </Link>
          <button
            className="md:hidden p-2"
            onClick={() => setOpen(!open)}
            aria-label="Toggle menu"
          >
            {open ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>
      </div>

      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            className="border-t border-border/40 md:hidden overflow-hidden"
          >
            <nav className="container mx-auto px-4 py-4 flex flex-col gap-3">
              {navLinks.map((link) => (
                <Link
                  key={link.href}
                  href={link.href}
                  onClick={() => setOpen(false)}
                  className={cn(
                    "text-sm font-medium py-2 transition-colors",
                    pathname === link.href
                      ? "text-primary"
                      : "text-muted-foreground",
                  )}
                >
                  {link.label}
                </Link>
              ))}
              <Link
                href="/developers"
                onClick={() => setOpen(false)}
                className="text-sm font-medium text-muted-foreground py-2"
              >
                Developers
              </Link>
              <button
                onClick={() => { toggleTheme(); setOpen(false); }}
                className="flex items-center gap-2 text-sm font-medium text-muted-foreground py-2"
              >
                {theme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
                {theme === "dark" ? "Light Mode" : "Dark Mode"}
              </button>
            </nav>
          </motion.div>
        )}
      </AnimatePresence>
    </header>
  );
}
