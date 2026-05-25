import type { Config } from "tailwindcss";
import animate from "tailwindcss-animate";

/**
 * =========================================================
 * AutoCTO Tailwind Base Configuration
 * =========================================================
 */

const config: Config = {
  darkMode: ["class"],

  content: [
    /**
     * =====================================================
     * Apps
     * =====================================================
     */

    "../../apps/web/app/**/*.{ts,tsx}",
    "../../apps/web/components/**/*.{ts,tsx}",
    "../../apps/web/lib/**/*.{ts,tsx}",

    /**
     * =====================================================
     * Shared Packages
     * =====================================================
     */

    "../../packages/ui/src/**/*.{ts,tsx}",

    /**
     * =====================================================
     * Docs / MDX
     * =====================================================
     */

    "../../docs/**/*.{md,mdx}",

    /**
     * =====================================================
     * Internal Components
     * =====================================================
     */

    "../../internal/**/*.{ts,tsx}"
  ],

  theme: {
    container: {
      center: true,
      padding: "2rem",

      screens: {
        "2xl": "1400px"
      }
    },

    extend: {
      /**
       * ===================================================
       * Colors
       * ===================================================
       */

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

        /**
         * =================================================
         * AutoCTO Brand Colors
         * =================================================
         */

        autocto: {
          black: "#050816",

          blue: {
            50: "#eef6ff",
            100: "#d9ebff",
            200: "#bcdcff",
            300: "#8dc5ff",
            400: "#57a4ff",
            500: "#2f80ff",
            600: "#1b63f5",
            700: "#154fe1",
            800: "#1841b6",
            900: "#1a3a8f"
          },

          purple: {
            500: "#7c3aed",
            600: "#6d28d9",
            700: "#5b21b6"
          },

          green: {
            500: "#10b981"
          },

          red: {
            500: "#ef4444"
          },

          yellow: {
            500: "#f59e0b"
          }
        }
      },

      /**
       * ===================================================
       * Border Radius
       * ===================================================
       */

      borderRadius: {
        lg: "var(--radius)",
        md: "calc(var(--radius) - 2px)",
        sm: "calc(var(--radius) - 4px)",

        "2xl": "1rem",
        "3xl": "1.5rem"
      },

      /**
       * ===================================================
       * Typography
       * ===================================================
       */

      fontFamily: {
        sans: [
          "Inter",
          "ui-sans-serif",
          "system-ui",
          "sans-serif"
        ],

        mono: [
          "JetBrains Mono",
          "ui-monospace",
          "monospace"
        ]
      },

      /**
       * ===================================================
       * Shadows
       * ===================================================
       */

      boxShadow: {
        glow: "0 0 20px rgba(47, 128, 255, 0.35)",

        card: "0 10px 30px rgba(0, 0, 0, 0.08)",

        terminal: "0 0 30px rgba(16, 185, 129, 0.2)"
      },

      /**
       * ===================================================
       * Backgrounds
       * ===================================================
       */

      backgroundImage: {
        "grid-pattern":
          "linear-gradient(to right, rgba(255,255,255,0.06) 1px, transparent 1px), linear-gradient(to bottom, rgba(255,255,255,0.06) 1px, transparent 1px)",

        "hero-gradient":
          "radial-gradient(circle at top, rgba(47,128,255,0.25), transparent 55%)",

        "terminal-gradient":
          "linear-gradient(180deg, rgba(16,185,129,0.12), rgba(5,8,22,0))"
      },

      backgroundSize: {
        grid: "40px 40px"
      },

      /**
       * ===================================================
       * Keyframes
       * ===================================================
       */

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

        pulseGlow: {
          "0%, 100%": {
            opacity: "1"
          },

          "50%": {
            opacity: "0.6"
          }
        },

        float: {
          "0%, 100%": {
            transform: "translateY(0px)"
          },

          "50%": {
            transform: "translateY(-6px)"
          }
        },

        scanline: {
          "0%": {
            transform: "translateY(-100%)"
          },

          "100%": {
            transform: "translateY(100%)"
          }
        }
      },

      /**
       * ===================================================
       * Animations
       * ===================================================
       */

      animation: {
        "accordion-down": "accordion-down 0.2s ease-out",

        "accordion-up": "accordion-up 0.2s ease-out",

        glow: "pulseGlow 2s ease-in-out infinite",

        float: "float 5s ease-in-out infinite",

        scanline: "scanline 4s linear infinite"
      },

      /**
       * ===================================================
       * Spacing
       * ===================================================
       */

      spacing: {
        18: "4.5rem",
        22: "5.5rem",
        26: "6.5rem",
        30: "7.5rem"
      },

      /**
       * ===================================================
       * Z-Index
       * ===================================================
       */

      zIndex: {
        60: "60",
        70: "70",
        80: "80",
        90: "90",
        100: "100"
      },

      /**
       * ===================================================
       * Screens
       * ===================================================
       */

      screens: {
        xs: "480px",
        "3xl": "1800px"
      },

      /**
       * ===================================================
       * Transition Timing
       * ===================================================
       */

      transitionTimingFunction: {
        smooth: "cubic-bezier(0.4, 0, 0.2, 1)"
      }
    }
  },

  plugins: [
    animate
  ]
};

export default config;