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

import { motion } from "framer-motion";
import Image from "next/image";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import {
  FaGithub,
  FaLinkedin,
  FaGlobe,
  FaEnvelope,
} from "react-icons/fa";
import { ExternalLink } from "lucide-react";

const skills = [
  "Applied Machine Learning",
  "Deep Learning",
  "Generative AI",
  "LLMs",
  "MLOps",
  "Full Stack Development",
];

const socialLinks = [
  { icon: FaGithub, href: "https://github.com/PawanSimha", label: "GitHub" },
  { icon: FaLinkedin, href: "https://www.linkedin.com/in/pawansimha/", label: "LinkedIn" },
  { icon: FaGlobe, href: "https://portfolio-pawansimha.vercel.app", label: "Portfolio" },
  { icon: FaEnvelope, href: "mailto:iampawansimha.2004@gmail.com", label: "Email" },
];

export function DeveloperSection() {
  return (
    <section className="border-t border-border/40 px-4 py-12 md:py-16">
      <div className="container mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5 }}
          className="max-w-6xl mx-auto"
        >
          {/* Single Premium Profile Card */}
          <Card className="overflow-hidden">
            <CardContent className="p-0">
              {/* Two-column layout with vertical divider on desktop */}
              <div className="relative flex flex-col lg:flex-row">
                {/* Left Column: Profile */}
                <div className="relative flex flex-col items-center justify-center lg:w-1/3 p-6 md:p-8 lg:border-r lg:border-border/40">
                  {/* Circular Profile Image */}
                  <motion.div
                    initial={{ opacity: 0, scale: 0.9, y: 20 }}
                    whileInView={{ opacity: 1, scale: 1, y: 0 }}
                    viewport={{ once: true }}
                    transition={{ duration: 0.6, ease: "easeOut" }}
                    className="relative mb-6"
                  >
                    <div className="relative">
                      {/* Main circular frame */}
                      <div className="relative rounded-full border-4 border-border bg-background shadow-lg overflow-hidden">
                        <Image
                          src="/images/pawan-simha.webp"
                          alt="Pawan Simha R - AI & Machine Learning Engineer"
                          width={200}
                          height={200}
                          className="rounded-full object-cover hover:scale-[1.03] transition-transform duration-500"
                          loading="lazy"
                          sizes="(max-width: 1024px) 160px, 200px"
                        />
                      </div>
                    </div>
                  </motion.div>

                  {/* Name & Title */}
                  <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    whileInView={{ opacity: 1, y: 0 }}
                    viewport={{ once: true }}
                    transition={{ duration: 0.5, delay: 0.1 }}
                    className="text-center w-full px-4"
                  >
                    <h2 className="text-xl md:text-2xl lg:text-3xl font-bold tracking-tight mb-2 whitespace-nowrap overflow-hidden">
                      Pawan Simha R
                    </h2>
                    <p className="text-base md:text-lg text-muted-foreground font-medium mb-1">
                      AI & Machine Learning Engineer
                    </p>
                    <p className="text-sm text-muted-foreground/80 mb-5 max-w-xs mx-auto">
                      Building intelligent systems that solve real-world problems
                    </p>

                    {/* Social Links Row */}
                    <div className="flex items-center justify-center gap-2.5 mb-6">
                      {socialLinks.map((social, i) => (
                        <motion.a
                          key={social.label}
                          href={social.href}
                          target="_blank"
                          rel="noopener noreferrer"
                          aria-label={social.label}
                          initial={{ opacity: 0, y: 10, scale: 0.9 }}
                          whileInView={{ opacity: 1, y: 0, scale: 1 }}
                          viewport={{ once: true }}
                          transition={{ duration: 0.3, delay: 0.2 + i * 0.06, type: "spring", stiffness: 300 }}
                          className="group inline-flex h-9 w-9 items-center justify-center rounded-lg border border-border bg-background hover:border-primary/50 hover:bg-primary/5 hover:scale-110 hover:shadow-lg transition-all duration-300"
                        >
                          <social.icon className="h-4.5 w-4.5 text-muted-foreground group-hover:text-primary transition-colors duration-200" />
                        </motion.a>
                      ))}
                    </div>

                    {/* CTA Button */}
                    <motion.div
                      initial={{ opacity: 0, y: 20 }}
                      whileInView={{ opacity: 1, y: 0 }}
                      viewport={{ once: true }}
                      transition={{ duration: 0.5, delay: 0.4 }}
                    >
                      <Button
                        render={<a href="https://portfolio-pawansimha.vercel.app" target="_blank" rel="noopener noreferrer" />}
                        className="w-full sm:w-auto gap-1.5 px-5"
                      >
                        Let&apos;s Connect
                        <ExternalLink className="h-3.5 w-3.5" />
                      </Button>
                    </motion.div>
                  </motion.div>
                </div>

                {/* Right Column: Content */}
                <div className="relative flex-1 p-6 md:p-8 flex flex-col justify-center min-h-[400px]">
                  <motion.div
                    initial={{ opacity: 0, x: 20 }}
                    whileInView={{ opacity: 1, x: 0 }}
                    viewport={{ once: true }}
                    transition={{ duration: 0.5, delay: 0.1 }}
                    className="w-full"
                  >
                    {/* Section Badge */}
                    <div className="flex items-center gap-2 px-3 py-1 rounded-full border border-blue-200 bg-blue-50 text-blue-700 text-xs font-medium mb-6 w-fit dark:border-blue-800 dark:bg-blue-950 dark:text-blue-300">
                      <FaGithub className="h-3 w-3" />
                      Meet the Developer
                    </div>

                    {/* About Section */}
                    <div className="space-y-3 mb-6 text-left">
                      <p className="text-muted-foreground leading-relaxed text-sm md:text-base">
                        Passionate MCA student focused on Advanced Machine Learning,
                        Deep Learning, Generative AI, and MLOps. I specialize in
                        building production-grade intelligent systems through model
                        engineering, computer vision, and natural language processing.
                      </p>
                      <p className="text-muted-foreground leading-relaxed text-sm md:text-base">
                        My experience spans designing end-to-end ML systems, optimizing
                        models through experimentation and hyperparameter search,
                        integrating inference APIs into scalable web platforms, and
                        delivering explainable, reliable predictions. I&apos;m continuously
                        exploring LLM applications, MLOps, and AI product engineering.
                      </p>
                    </div>

                    {/* Skills Section */}
                    <div className="mb-6 text-left">
                      <h3 className="text-xs font-semibold text-foreground/60 uppercase tracking-wider mb-3">
                        Skills & Technologies
                      </h3>
                      <div className="flex flex-wrap gap-2">
                        {skills.map((skill, i) => (
                          <motion.span
                            key={skill}
                            initial={{ opacity: 0, scale: 0.9, y: 10 }}
                            whileInView={{ opacity: 1, scale: 1, y: 0 }}
                            viewport={{ once: true, margin: "-50px" }}
                            transition={{ duration: 0.3, delay: 0.2 + i * 0.04, type: "spring", stiffness: 300 }}
                          >
                            <Badge
                              variant="secondary"
                              className="text-[11px] px-2.5 py-1 hover:scale-[1.02] transition-transform duration-200 cursor-default"
                            >
                              {skill}
                            </Badge>
                          </motion.span>
                        ))}
                      </div>
                    </div>

                    {/* Quick Highlights */}
                    <div className="grid grid-cols-4 gap-3 pt-4 border-t border-border/40">
                      <div className="p-2 rounded-lg bg-muted/30 hover:bg-muted/50 transition-colors text-center">
                        <p className="text-lg font-bold text-primary">13K+</p>
                        <p className="text-[10px] text-muted-foreground mt-0.5 leading-tight">Startups Analyzed</p>
                      </div>
                      <div className="p-2 rounded-lg bg-muted/30 hover:bg-muted/50 transition-colors text-center">
                        <p className="text-lg font-bold text-primary">6</p>
                        <p className="text-[10px] text-muted-foreground mt-0.5 leading-tight">Model Families</p>
                      </div>
                      <div className="p-2 rounded-lg bg-muted/30 hover:bg-muted/50 transition-colors text-center">
                        <p className="text-lg font-bold text-primary">0.834</p>
                        <p className="text-[10px] text-muted-foreground mt-0.5 leading-tight">ROC-AUC Score</p>
                      </div>
                      <div className="p-2 rounded-lg bg-muted/30 hover:bg-muted/50 transition-colors text-center">
                        <p className="text-lg font-bold text-primary">76.8%</p>
                        <p className="text-[10px] text-muted-foreground mt-0.5 leading-tight">Accuracy</p>
                      </div>
                    </div>
                  </motion.div>
                </div>
              </div>
            </CardContent>
          </Card>
        </motion.div>
      </div>
    </section>
  );
}