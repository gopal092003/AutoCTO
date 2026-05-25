/* =========================================================
 * AutoCTO Design Tokens — Typography
 * ========================================================= */

export const typography = {
  /* =======================================================
   * Font Families
   * ======================================================= */

  fontFamily: {
    sans: [
      "Inter",
      "ui-sans-serif",
      "system-ui",
      "-apple-system",
      "BlinkMacSystemFont",
      "\"Segoe UI\"",
      "sans-serif",
    ].join(", "),

    mono: [
      "\"JetBrains Mono\"",
      "\"Fira Code\"",
      "\"SFMono-Regular\"",
      "ui-monospace",
      "monospace",
    ].join(", "),

    display: [
      "\"Space Grotesk\"",
      "Inter",
      "sans-serif",
    ].join(", "),
  },

  /* =======================================================
   * Font Sizes
   * ======================================================= */

  fontSize: {
    xs: [
      "0.75rem",
      {
        lineHeight:
          "1rem",

        letterSpacing:
          "0.01em",
      },
    ],

    sm: [
      "0.875rem",
      {
        lineHeight:
          "1.25rem",

        letterSpacing:
          "0em",
      },
    ],

    base: [
      "1rem",
      {
        lineHeight:
          "1.5rem",

        letterSpacing:
          "0em",
      },
    ],

    lg: [
      "1.125rem",
      {
        lineHeight:
          "1.75rem",

        letterSpacing:
          "-0.01em",
      },
    ],

    xl: [
      "1.25rem",
      {
        lineHeight:
          "1.75rem",

        letterSpacing:
          "-0.015em",
      },
    ],

    "2xl": [
      "1.5rem",
      {
        lineHeight:
          "2rem",

        letterSpacing:
          "-0.02em",
      },
    ],

    "3xl": [
      "1.875rem",
      {
        lineHeight:
          "2.25rem",

        letterSpacing:
          "-0.025em",
      },
    ],

    "4xl": [
      "2.25rem",
      {
        lineHeight:
          "2.5rem",

        letterSpacing:
          "-0.03em",
      },
    ],

    "5xl": [
      "3rem",
      {
        lineHeight:
          "1",

        letterSpacing:
          "-0.04em",
      },
    ],

    "6xl": [
      "3.75rem",
      {
        lineHeight:
          "1",

        letterSpacing:
          "-0.045em",
      },
    ],

    "7xl": [
      "4.5rem",
      {
        lineHeight:
          "1",

        letterSpacing:
          "-0.05em",
      },
    ],

    "8xl": [
      "6rem",
      {
        lineHeight:
          "1",

        letterSpacing:
          "-0.06em",
      },
    ],

    "9xl": [
      "8rem",
      {
        lineHeight:
          "1",

        letterSpacing:
          "-0.07em",
      },
    ],
  },

  /* =======================================================
   * Font Weights
   * ======================================================= */

  fontWeight: {
    thin: "100",

    extralight: "200",

    light: "300",

    normal: "400",

    medium: "500",

    semibold: "600",

    bold: "700",

    extrabold: "800",

    black: "900",
  },

  /* =======================================================
   * Line Heights
   * ======================================================= */

  lineHeight: {
    none: "1",

    tight: "1.1",

    snug: "1.3",

    normal: "1.5",

    relaxed: "1.625",

    loose: "2",
  },

  /* =======================================================
   * Letter Spacing
   * ======================================================= */

  letterSpacing: {
    tighter: "-0.05em",

    tight: "-0.025em",

    normal: "0em",

    wide: "0.025em",

    wider: "0.05em",

    widest: "0.1em",
  },

  /* =======================================================
   * Text Styles
   * ======================================================= */

  textStyles: {
    hero: {
      fontFamily:
        "\"Space Grotesk\", sans-serif",

      fontSize:
        "4.5rem",

      lineHeight:
        "1",

      fontWeight:
        "700",

      letterSpacing:
        "-0.05em",
    },

    h1: {
      fontSize:
        "3rem",

      lineHeight:
        "1.1",

      fontWeight:
        "700",

      letterSpacing:
        "-0.04em",
    },

    h2: {
      fontSize:
        "2.25rem",

      lineHeight:
        "1.15",

      fontWeight:
        "700",

      letterSpacing:
        "-0.03em",
    },

    h3: {
      fontSize:
        "1.875rem",

      lineHeight:
        "1.2",

      fontWeight:
        "600",

      letterSpacing:
        "-0.025em",
    },

    h4: {
      fontSize:
        "1.5rem",

      lineHeight:
        "1.3",

      fontWeight:
        "600",

      letterSpacing:
        "-0.02em",
    },

    h5: {
      fontSize:
        "1.25rem",

      lineHeight:
        "1.4",

      fontWeight:
        "600",

      letterSpacing:
        "-0.015em",
    },

    h6: {
      fontSize:
        "1.125rem",

      lineHeight:
        "1.5",

      fontWeight:
        "600",

      letterSpacing:
        "-0.01em",
    },

    body: {
      fontSize:
        "1rem",

      lineHeight:
        "1.75",

      fontWeight:
        "400",

      letterSpacing:
        "0em",
    },

    bodySmall: {
      fontSize:
        "0.875rem",

      lineHeight:
        "1.6",

      fontWeight:
        "400",

      letterSpacing:
        "0em",
    },

    caption: {
      fontSize:
        "0.75rem",

      lineHeight:
        "1.4",

      fontWeight:
        "500",

      letterSpacing:
        "0.01em",
    },

    code: {
      fontFamily:
        "\"JetBrains Mono\", monospace",

      fontSize:
        "0.875rem",

      lineHeight:
        "1.6",

      fontWeight:
        "500",
    },

    button: {
      fontSize:
        "0.875rem",

      lineHeight:
        "1",

      fontWeight:
        "600",

      letterSpacing:
        "0em",
    },
  },

  /* =======================================================
   * Responsive Typography
   * ======================================================= */

  responsive: {
    h1: {
      mobile:
        "2.5rem",

      tablet:
        "3rem",

      desktop:
        "4rem",
    },

    h2: {
      mobile:
        "2rem",

      tablet:
        "2.5rem",

      desktop:
        "3rem",
    },

    h3: {
      mobile:
        "1.5rem",

      tablet:
        "1.875rem",

      desktop:
        "2.25rem",
    },

    body: {
      mobile:
        "1rem",

      tablet:
        "1rem",

      desktop:
        "1.125rem",
    },
  },

  /* =======================================================
   * Prose
   * ======================================================= */

  prose: {
    maxWidth:
      "70ch",

    paragraphSpacing:
      "1.5em",

    headingSpacing:
      "1.2em",

    codePadding:
      "0.2em 0.4em",

    quoteBorderWidth:
      "4px",
  },
} as const;

/* =========================================================
 * Typography Types
 * ========================================================= */

export type TypographyTokens =
  typeof typography;

export type FontSizeTokens =
  keyof typeof typography.fontSize;

export type FontWeightTokens =
  keyof typeof typography.fontWeight;

export type TextStyleTokens =
  keyof typeof typography.textStyles;

/* =========================================================
 * Default Export
 * ========================================================= */

export default typography;