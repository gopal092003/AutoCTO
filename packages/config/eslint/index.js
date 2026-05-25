const path = require("node:path");

/**
 * =========================================================
 * AutoCTO ESLint Configuration
 * =========================================================
 */

module.exports = {
  root: true,

  env: {
    node: true,
    es2022: true,
    browser: true
  },

  parser: "@typescript-eslint/parser",

  parserOptions: {
    ecmaVersion: "latest",
    sourceType: "module",
    project: true,
    tsconfigRootDir: process.cwd()
  },

  plugins: [
    "@typescript-eslint",
    "import",
    "unused-imports",
    "simple-import-sort",
    "security",
    "promise",
    "sonarjs"
  ],

  extends: [
    "eslint:recommended",

    "plugin:@typescript-eslint/recommended",
    "plugin:@typescript-eslint/strict-type-checked",
    "plugin:@typescript-eslint/stylistic-type-checked",

    "plugin:import/recommended",
    "plugin:import/typescript",

    "plugin:promise/recommended",

    "plugin:security/recommended",

    "plugin:sonarjs/recommended-legacy",

    "prettier"
  ],

  settings: {
    "import/resolver": {
      typescript: {
        project: [
          path.resolve(process.cwd(), "tsconfig.json")
        ]
      }
    }
  },

  ignorePatterns: [
    "node_modules/",
    "dist/",
    "build/",
    ".next/",
    ".turbo/",
    "coverage/",
    "*.config.js",
    "*.config.cjs",
    "*.config.mjs",
    "*.generated.ts",
    "*.gen.ts"
  ],

  rules: {
    /**
     * =====================================================
     * TypeScript
     * =====================================================
     */

    "@typescript-eslint/consistent-type-imports": [
      "error",
      {
        prefer: "type-imports",
        fixStyle: "inline-type-imports"
      }
    ],

    "@typescript-eslint/consistent-type-definitions": [
      "error",
      "interface"
    ],

    "@typescript-eslint/no-explicit-any": "warn",

    "@typescript-eslint/no-floating-promises": "error",

    "@typescript-eslint/no-misused-promises": [
      "error",
      {
        checksVoidReturn: false
      }
    ],

    "@typescript-eslint/no-unused-vars": "off",

    "@typescript-eslint/require-await": "error",

    "@typescript-eslint/await-thenable": "error",

    "@typescript-eslint/strict-boolean-expressions": [
      "error",
      {
        allowNullableBoolean: false,
        allowNullableObject: false,
        allowString: false,
        allowNumber: false
      }
    ],

    /**
     * =====================================================
     * Imports
     * =====================================================
     */

    "import/no-cycle": "error",

    "import/no-duplicates": "error",

    "import/order": "off",

    "simple-import-sort/imports": "error",

    "simple-import-sort/exports": "error",

    "unused-imports/no-unused-imports": "error",

    "unused-imports/no-unused-vars": [
      "warn",
      {
        vars: "all",
        varsIgnorePattern: "^_",
        args: "after-used",
        argsIgnorePattern: "^_"
      }
    ],

    /**
     * =====================================================
     * General Quality
     * =====================================================
     */

    "no-console": [
      "warn",
      {
        allow: [
          "warn",
          "error"
        ]
      }
    ],

    "no-debugger": "error",

    "no-alert": "error",

    "eqeqeq": [
      "error",
      "always"
    ],

    "curly": [
      "error",
      "all"
    ],

    "prefer-const": "error",

    "object-shorthand": [
      "error",
      "always"
    ],

    "no-var": "error",

    /**
     * =====================================================
     * Promise Safety
     * =====================================================
     */

    "promise/always-return": "off",

    "promise/no-return-wrap": "error",

    "promise/param-names": "error",

    "promise/catch-or-return": "off",

    /**
     * =====================================================
     * Security
     * =====================================================
     */

    "security/detect-object-injection": "off",

    "security/detect-non-literal-fs-filename": "warn",

    "security/detect-child-process": "warn",

    "security/detect-eval-with-expression": "error",

    "security/detect-unsafe-regex": "warn",

    /**
     * =====================================================
     * SonarJS
     * =====================================================
     */

    "sonarjs/cognitive-complexity": [
      "warn",
      20
    ],

    "sonarjs/no-duplicate-string": "off",

    /**
     * =====================================================
     * Style
     * =====================================================
     */

    "semi": [
      "error",
      "always"
    ],

    "quotes": [
      "error",
      "double",
      {
        avoidEscape: true
      }
    ]
  },

  overrides: [
    /**
     * =====================================================
     * Next.js Frontend
     * =====================================================
     */

    {
      files: [
        "apps/web/**/*.{ts,tsx}"
      ],

      extends: [
        "next/core-web-vitals"
      ],

      rules: {
        "@typescript-eslint/no-misused-promises": "off"
      }
    },

    /**
     * =====================================================
     * Test Files
     * =====================================================
     */

    {
      files: [
        "**/*.test.ts",
        "**/*.spec.ts",
        "**/*.test.tsx",
        "**/*.spec.tsx"
      ],

      env: {
        jest: true
      },

      rules: {
        "@typescript-eslint/no-explicit-any": "off",

        "@typescript-eslint/unbound-method": "off",

        "sonarjs/no-duplicate-string": "off"
      }
    },

    /**
     * =====================================================
     * Config Files
     * =====================================================
     */

    {
      files: [
        "*.config.js",
        "*.config.cjs",
        "*.config.mjs"
      ],

      rules: {
        "@typescript-eslint/no-var-requires": "off"
      }
    }
  ]
};