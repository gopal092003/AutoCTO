"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import { ArrowRight, Sparkles } from "lucide-react";

export default function Hero() {
  return (
    <section className="relative">
      <div className="mx-auto flex min-h-[74vh] max-w-7xl flex-col items-center justify-center px-6 text-center">

        {/* Badge */}

        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="inline-flex items-center gap-2 rounded-full border border-[var(--border)] bg-[var(--surface)]/60 px-5 py-2 text-sm font-medium backdrop-blur-md"
        >
          <Sparkles
            size={16}
            className="text-[var(--accent)]"
          />

          AI Powered Hiring Ecosystem
        </motion.div>

        {/* Heading */}

        <motion.h1
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.15, duration: 0.6 }}
          className="mt-10 max-w-5xl text-5xl font-black leading-[1.05] tracking-tight md:text-7xl"
        >
          Beyond Resumes.
          <br />

          Beyond Job Boards.
          <br />

          <span className="text-[var(--accent)]">
            Welcome to AI Hiring.
          </span>
        </motion.h1>

        {/* Subtitle */}

        <motion.p
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.3 }}
          className="mt-8 max-w-3xl text-lg leading-8 text-[var(--muted)] md:text-xl"
        >
          HireHub connects recruiters and professionals through intelligent
          matching, AI-powered assessments, portfolio analysis, and automated
          hiring workflows—all in one modern hiring ecosystem.
        </motion.p>

        {/* CTA */}

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.45 }}
          className="mt-14 flex flex-wrap items-center justify-center gap-5"
        >
          <Link
            href="#choose-role"
            className="inline-flex items-center gap-2 rounded-full bg-[var(--accent)] px-8 py-4 text-lg font-bold text-white transition hover:-translate-y-1 hover:shadow-xl"
          >
            Choose Your Experience

            <ArrowRight size={20} />
          </Link>

          <Link
            href="/about"
            className="rounded-full border border-[var(--border)] bg-[var(--surface)]/60 px-8 py-4 text-lg font-semibold backdrop-blur-md transition hover:border-[var(--accent)] hover:text-[var(--accent)]"
          >
            Learn More
          </Link>
        </motion.div>

      </div>
    </section>
  );
}