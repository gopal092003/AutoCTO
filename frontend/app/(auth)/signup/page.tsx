"use client";

import Link from "next/link";

export default function SignupPage() {
  return (
    <section className="w-full">
      <div
        className="rounded-3xl border p-8 shadow-xl backdrop-blur-xl"
        style={{
          background: "var(--surface)",
          borderColor: "var(--border)",
          boxShadow: "0 20px 60px var(--shadow)",
        }}
      >
        <div className="mb-8 text-center">
          <h1 className="text-4xl font-extrabold">
            Join <span style={{ color: "var(--accent)" }}>AutoCTO</span>
          </h1>

          <p
            className="mt-3 text-sm"
            style={{ color: "var(--muted)" }}
          >
            Create your account to start managing projects.
          </p>
        </div>

        <form className="space-y-5">
          <div>
            <label
              className="mb-2 block text-sm font-semibold"
              style={{ color: "var(--text2)" }}
            >
              Email
            </label>

            <input
              type="email"
              placeholder="you@example.com"
              className="w-full rounded-xl border px-4 py-3 outline-none transition"
              style={{
                borderColor: "var(--border)",
                background: "var(--surface2)",
              }}
            />
          </div>

          <div>
            <label
              className="mb-2 block text-sm font-semibold"
              style={{ color: "var(--text2)" }}
            >
              Password
            </label>

            <input
              type="password"
              placeholder="••••••••"
              className="w-full rounded-xl border px-4 py-3 outline-none transition"
              style={{
                borderColor: "var(--border)",
                background: "var(--surface2)",
              }}
            />
          </div>

          <div>
            <label
              className="mb-2 block text-sm font-semibold"
              style={{ color: "var(--text2)" }}
            >
              Confirm Password
            </label>

            <input
              type="password"
              placeholder="••••••••"
              className="w-full rounded-xl border px-4 py-3 outline-none transition"
              style={{
                borderColor: "var(--border)",
                background: "var(--surface2)",
              }}
            />
          </div>

          <button type="submit" className="btn-primary w-full">
            Create Account
          </button>
        </form>

        <div className="mt-8 text-center text-sm">
          <span style={{ color: "var(--muted)" }}>
            Already have an account?
          </span>

          <Link
            href="/login"
            className="ml-2 font-semibold transition"
            style={{ color: "var(--accent)" }}
          >
            Login
          </Link>
        </div>
      </div>
    </section>
  );
}