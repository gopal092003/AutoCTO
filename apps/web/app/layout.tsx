import type {
  Metadata,
  Viewport
} from "next";

import {
  Inter
} from "next/font/google";

import "@/styles/globals.css";

import {
  cn
} from "@/lib/utils";

const inter = Inter({
  subsets: ["latin"],

  display: "swap",

  variable:
    "--font-sans"
});

export const metadata: Metadata =
  {
    metadataBase: new URL(
      process.env
        .NEXT_PUBLIC_APP_URL ??
        "http://localhost:3000"
    ),

    title: {
      default:
        "AutoCTO",

      template:
        "%s | AutoCTO"
    },

    description:
      "Deterministic multi-agent AI orchestration platform for enterprise software delivery, governance, security, deployment, auditability, and operational resilience.",

    applicationName:
      "AutoCTO",

    keywords: [
      "AutoCTO",
      "AI orchestration",
      "deterministic workflows",
      "enterprise governance",
      "autonomous SDLC",
      "auditability",
      "security orchestration",
      "deployment governance",
      "multi-agent systems"
    ],

    authors: [
      {
        name:
          "AutoCTO"
      }
    ],

    creator:
      "AutoCTO",

    publisher:
      "AutoCTO",

    robots: {
      index: false,

      follow: false
    },

    openGraph: {
      type: "website",

      locale: "en_US",

      url:
        process.env
          .NEXT_PUBLIC_APP_URL ??
        "http://localhost:3000",

      siteName:
        "AutoCTO",

      title:
        "AutoCTO",

      description:
        "Enterprise deterministic AI orchestration platform for governance-aware autonomous SDLC execution.",

      images: [
        {
          url:
            "/og-image.png",

          width: 1200,

          height: 630,

          alt:
            "AutoCTO Platform"
        }
      ]
    },

    twitter: {
      card:
        "summary_large_image",

      title:
        "AutoCTO",

      description:
        "Deterministic enterprise AI orchestration platform.",

      images: [
        "/og-image.png"
      ]
    },

    icons: {
      icon: "/favicon.ico",

      shortcut:
        "/favicon.ico",

      apple:
        "/favicon.ico"
    }
  };

export const viewport: Viewport =
  {
    width:
      "device-width",

    initialScale: 1,

    maximumScale: 1,

    themeColor:
      "#020617",

    colorScheme:
      "dark"
  };

export interface RootLayoutProperties {
  readonly children:
    React.ReactNode;
}

export default function RootLayout({
  children
}: RootLayoutProperties): React.ReactElement {
  return (
    <html
      lang="en"
      suppressHydrationWarning
    >
      <body
        className={cn(
          inter.variable,

          "min-h-screen bg-background font-sans antialiased",

          "selection:bg-primary/20 selection:text-foreground"
        )}
      >
        <div
          className={cn(
            "relative min-h-screen overflow-hidden"
          )}
        >
          <div
            className={cn(
              "pointer-events-none absolute inset-0"
            )}
          >
            <div
              className={cn(
                "absolute inset-0 bg-[radial-gradient(circle_at_top,rgba(59,130,246,0.12),transparent_45%)]"
              )}
            />

            <div
              className={cn(
                "absolute inset-0 bg-[linear-gradient(to_bottom,rgba(15,23,42,0.3),rgba(2,6,23,0.9))]"
              )}
            />

            <div
              className={cn(
                "absolute left-0 top-0 h-[600px] w-[600px] rounded-full bg-primary/5 blur-3xl"
              )}
            />

            <div
              className={cn(
                "absolute bottom-0 right-0 h-[500px] w-[500px] rounded-full bg-cyan-500/5 blur-3xl"
              )}
            />
          </div>

          <div
            className={cn(
              "relative z-10 flex min-h-screen flex-col"
            )}
          >
            <header
              className={cn(
                "sticky top-0 z-50 border-b border-border/60",
                "bg-background/80 backdrop-blur-xl"
              )}
            >
              <div
                className={cn(
                  "mx-auto flex h-16 w-full max-w-[1600px] items-center justify-between px-6"
                )}
              >
                <div
                  className={cn(
                    "flex items-center gap-4"
                  )}
                >
                  <div
                    className={cn(
                      "flex h-11 w-11 items-center justify-center rounded-2xl",
                      "border border-primary/20 bg-primary/10"
                    )}
                  >
                    <span
                      className={cn(
                        "text-lg font-bold tracking-tight text-primary"
                      )}
                    >
                      A
                    </span>
                  </div>

                  <div
                    className={cn(
                      "space-y-0.5"
                    )}
                  >
                    <div
                      className={cn(
                        "text-base font-semibold tracking-tight"
                      )}
                    >
                      AutoCTO
                    </div>

                    <div
                      className={cn(
                        "text-xs text-muted-foreground"
                      )}
                    >
                      Deterministic Autonomous
                      SDLC Orchestration
                    </div>
                  </div>
                </div>

                <div
                  className={cn(
                    "hidden items-center gap-2 lg:flex"
                  )}
                >
                  <div
                    className={cn(
                      "rounded-full border border-emerald-500/20 bg-emerald-500/10 px-3 py-1.5"
                    )}
                  >
                    <span
                      className={cn(
                        "text-xs font-medium text-emerald-400"
                      )}
                    >
                      Governance Active
                    </span>
                  </div>

                  <div
                    className={cn(
                      "rounded-full border border-primary/20 bg-primary/10 px-3 py-1.5"
                    )}
                  >
                    <span
                      className={cn(
                        "text-xs font-medium text-primary"
                      )}
                    >
                      Deterministic Runtime
                    </span>
                  </div>

                  <div
                    className={cn(
                      "rounded-full border border-border bg-card px-3 py-1.5"
                    )}
                  >
                    <span
                      className={cn(
                        "text-xs font-medium text-muted-foreground"
                      )}
                    >
                      Audit Traceability
                    </span>
                  </div>
                </div>
              </div>
            </header>

            <main
              className={cn(
                "flex-1"
              )}
            >
              {children}
            </main>
          </div>
        </div>
      </body>
    </html>
  );
}