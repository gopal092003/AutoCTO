/**
 * =========================================================
 * AutoCTO Prettier Configuration
 * =========================================================
 */

module.exports = {
  /**
   * =======================================================
   * Formatting
   * =======================================================
   */

  semi: true,

  singleQuote: false,

  quoteProps: "as-needed",

  trailingComma: "es5",

  bracketSpacing: true,

  bracketSameLine: false,

  arrowParens: "always",

  jsxSingleQuote: false,

  proseWrap: "preserve",

  htmlWhitespaceSensitivity: "css",

  endOfLine: "lf",

  /**
   * =======================================================
   * Width
   * =======================================================
   */

  printWidth: 80,

  tabWidth: 2,

  useTabs: false,

  /**
   * =======================================================
   * Embedded Languages
   * =======================================================
   */

  embeddedLanguageFormatting: "auto",

  /**
   * =======================================================
   * Plugins
   * =======================================================
   */

  plugins: [
    "prettier-plugin-tailwindcss"
  ],

  /**
   * =======================================================
   * Tailwind
   * =======================================================
   */

  tailwindFunctions: [
    "clsx",
    "cn",
    "cva",
    "twMerge"
  ],

  /**
   * =======================================================
   * File Overrides
   * =======================================================
   */

  overrides: [
    {
      files: "*.md",

      options: {
        proseWrap: "always"
      }
    },

    {
      files: "*.yaml",

      options: {
        singleQuote: false
      }
    },

    {
      files: "*.yml",

      options: {
        singleQuote: false
      }
    },

    {
      files: "*.json",

      options: {
        trailingComma: "none"
      }
    }
  ]
};