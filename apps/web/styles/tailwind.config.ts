import type { Config } from "tailwindcss";

import animate from "tailwindcss-animate";

const configuration: Config = {
  darkMode: ["class"],

  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}",
    "./store/**/*.{ts,tsx}",

    "../../packages/ui/src/**/*.{ts,tsx}"
  ],

  theme: {
    container: {
      center: true,

      padding: "2rem",

      screens: {
        "2xl": "1440px"
      }
    },

    extend: {
      colors: {
        border: "hsl(var(--border))",

        input: "hsl(var(--input))",

        ring: "hsl(var(--ring))",

        background: "hsl(var(--background))",

        foreground: "hsl(var(--foreground))",

        primary: {
          DEFAULT: "hsl(var(--primary))",

          foreground: "hsl(var(--primary-foreground))"
        },

        secondary: {
          DEFAULT: "hsl(var(--secondary))",

          foreground: "hsl(var(--secondary-foreground))"
        },

        destructive: {
          DEFAULT: "hsl(var(--destructive))",

          foreground: "hsl(var(--destructive-foreground))"
        },

        muted: {
          DEFAULT: "hsl(var(--muted))",

          foreground: "hsl(var(--muted-foreground))"
        },

        accent: {
          DEFAULT: "hsl(var(--accent))",

          foreground: "hsl(var(--accent-foreground))"
        },

        popover: {
          DEFAULT: "hsl(var(--popover))",

          foreground: "hsl(var(--popover-foreground))"
        },

        card: {
          DEFAULT: "hsl(var(--card))",

          foreground: "hsl(var(--card-foreground))"
        },

        sidebar: {
          DEFAULT: "hsl(var(--sidebar-background))",

          foreground: "hsl(var(--sidebar-foreground))",

          border: "hsl(var(--sidebar-border))"
        },

        terminal: {
          DEFAULT: "hsl(var(--terminal-background))",

          foreground: "hsl(var(--terminal-foreground))"
        },

        audit: {
          success: "hsl(var(--audit-success))",

          warning: "hsl(var(--audit-warning))",

          danger: "hsl(var(--audit-danger))"
        },

        workflow: {
          running: "hsl(var(--workflow-running))",

          success: "hsl(var(--workflow-success))",

          failed: "hsl(var(--workflow-failed))",

          paused: "hsl(var(--workflow-paused))"
        }
      },

      borderRadius: {
        lg: "var(--radius)",

        md: "calc(var(--radius) - 2px)",

        sm: "calc(var(--radius) - 4px)"
      },

      fontFamily: {
        sans: [
          "Inter",
          "ui-sans-serif",
          "system-ui",
          "sans-serif"
        ],

        mono: [
          "JetBrains Mono",
          "Fira Code",
          "monospace"
        ]
      },

      boxShadow: {
        glass:
          "0 8px 32px rgba(0, 0, 0, 0.35)",

        workflow:
          "0 0 0 1px rgba(59, 130, 246, 0.2), 0 12px 30px rgba(0, 0, 0, 0.35)",

        terminal:
          "0 10px 24px rgba(0, 0, 0, 0.45)"
      },

      keyframes: {
        "accordion-down": {
          from: {
            height: "0"
          },

          to: {
            height: "var(--radix-accordion-content-height)"
          }
        },

        "accordion-up": {
          from: {
            height: "var(--radix-accordion-content-height)"
          },

          to: {
            height: "0"
          }
        },

        "pulse-soft": {
          "0%": {
            opacity: "0.72"
          },

          "50%": {
            opacity: "1"
          },

          "100%": {
            opacity: "0.72"
          }
        },

        shimmer: {
          "0%": {
            backgroundPosition: "-200% 0"
          },

          "100%": {
            backgroundPosition: "200% 0"
          }
        }
      },

      animation: {
        "accordion-down":
          "accordion-down 0.2s ease-out",

        "accordion-up":
          "accordion-up 0.2s ease-out",

        "pulse-soft":
          "pulse-soft 2.5s ease-in-out infinite",

        shimmer:
          "shimmer 2.5s linear infinite"
      },

      backgroundImage: {
        "grid-pattern":
          "linear-gradient(rgba(255,255,255,0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.03) 1px, transparent 1px)",

        "terminal-gradient":
          "linear-gradient(180deg, rgba(15,23,42,1) 0%, rgba(2,6,23,1) 100%)"
      },

      backgroundSize: {
        grid: "32px 32px"
      },

      transitionTimingFunction: {
        operational:
          "cubic-bezier(0.16, 1, 0.3, 1)"
      }
    }
  },

  plugins: [animate]
};

export default configuration;