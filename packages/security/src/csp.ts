/* =========================================================
 * AutoCTO Content Security Policy (CSP)
 * ========================================================= */

import helmet from "helmet";

import type {
  RequestHandler,
} from "express";

import {
  logger,
} from "@autocto/logger";

/* =========================================================
 * Environment
 * ========================================================= */

const NODE_ENV =
  process.env.NODE_ENV ??
  "development";

const FRONTEND_URL =
  process.env.FRONTEND_URL ??
  "http://localhost:3000";

const API_URL =
  process.env.API_URL ??
  "http://localhost:4000";

const ENABLE_CSP_REPORT_ONLY =
  process.env
    .ENABLE_CSP_REPORT_ONLY ===
  "true";

/* =========================================================
 * CSP Directives
 * ========================================================= */

export const cspDirectives = {
  defaultSrc: [
    "'self'",
  ],

  scriptSrc: [
    "'self'",

    "'unsafe-inline'",

    "https://cdn.jsdelivr.net",

    "https://www.googletagmanager.com",
  ],

  styleSrc: [
    "'self'",

    "'unsafe-inline'",

    "https://fonts.googleapis.com",

    "https://cdn.jsdelivr.net",
  ],

  imgSrc: [
    "'self'",

    "data:",

    "blob:",

    "https:",
  ],

  fontSrc: [
    "'self'",

    "https://fonts.gstatic.com",

    "data:",
  ],

  connectSrc: [
    "'self'",

    API_URL,

    FRONTEND_URL,

    "https://api.openai.com",

    "https://api.anthropic.com",

    "https://generativelanguage.googleapis.com",

    "wss:",

    "ws:",
  ],

  mediaSrc: [
    "'self'",

    "blob:",
  ],

  objectSrc: [
    "'none'",
  ],

  frameSrc: [
    "'none'",
  ],

  workerSrc: [
    "'self'",

    "blob:",
  ],

  manifestSrc: [
    "'self'",
  ],

  baseUri: [
    "'self'",
  ],

  formAction: [
    "'self'",
  ],

  frameAncestors: [
    "'none'",
  ],

  upgradeInsecureRequests:
    NODE_ENV ===
    "production"
      ? []
      : null,
} as const;

/* =========================================================
 * Helmet CSP Middleware
 * ========================================================= */

export const cspMiddleware =
  (): RequestHandler => {
    logger.info({
      message:
        "Initializing CSP middleware",

      reportOnly:
        ENABLE_CSP_REPORT_ONLY,
    });

    return helmet.contentSecurityPolicy(
      {
        useDefaults: true,

        reportOnly:
          ENABLE_CSP_REPORT_ONLY,

        directives:
          cspDirectives,
      }
    );
  };

/* =========================================================
 * Additional Security Headers
 * ========================================================= */

export const securityHeadersMiddleware =
  (): RequestHandler[] => {
    return [
      helmet.frameguard({
        action: "deny",
      }),

      helmet.noSniff(),

      helmet.referrerPolicy({
        policy:
          "strict-origin-when-cross-origin",
      }),

      helmet.xssFilter(),

      helmet.dnsPrefetchControl(
        {
          allow: false,
        }
      ),

      helmet.hidePoweredBy(),

      helmet.hsts({
        maxAge:
          31536000,

        includeSubDomains:
          true,

        preload: true,
      }),

      helmet.ieNoOpen(),

      helmet.permittedCrossDomainPolicies(
        {
          permittedPolicies:
            "none",
        }
      ),

      helmet.originAgentCluster(),

      helmet.crossOriginEmbedderPolicy(
        {
          policy:
            "credentialless",
        }
      ),

      helmet.crossOriginOpenerPolicy(
        {
          policy:
            "same-origin",
        }
      ),

      helmet.crossOriginResourcePolicy(
        {
          policy:
            "same-site",
        }
      ),
    ];
  };

/* =========================================================
 * CSP Report Handler
 * ========================================================= */

export const cspReportHandler: RequestHandler =
  (
    req,
    res
  ) => {
    logger.warn({
      message:
        "CSP violation reported",

      report: req.body,
    });

    res.status(204).end();
  };

/* =========================================================
 * Nonce Generator
 * ========================================================= */

export const generateCspNonce =
  (): string => {
    return crypto
      .randomUUID()
      .replace(/-/g, "");
  };

/* =========================================================
 * Dynamic CSP Middleware
 * ========================================================= */

export const dynamicCspMiddleware =
  (): RequestHandler => {
    return (
      req,
      res,
      next
    ) => {
      const nonce =
        generateCspNonce();

      res.locals.cspNonce =
        nonce;

      const dynamicDirectives =
        {
          ...cspDirectives,

          scriptSrc: [
            ...cspDirectives.scriptSrc,

            `'nonce-${nonce}'`,
          ],

          styleSrc: [
            ...cspDirectives.styleSrc,

            `'nonce-${nonce}'`,
          ],
        };

      helmet.contentSecurityPolicy(
        {
          useDefaults:
            true,

          directives:
            dynamicDirectives,

          reportOnly:
            ENABLE_CSP_REPORT_ONLY,
        }
      )(
        req,
        res,
        next
      );
    };
  };

/* =========================================================
 * API-Specific CSP
 * ========================================================= */

export const apiCspMiddleware =
  (): RequestHandler => {
    return helmet.contentSecurityPolicy(
      {
        useDefaults: false,

        directives: {
          defaultSrc: [
            "'none'",
          ],

          connectSrc: [
            "'self'",
          ],

          frameAncestors:
            ["'none'"],

          formAction: [
            "'none'",
          ],

          baseUri: [
            "'none'",
          ],
        },
      }
    );
  };

/* =========================================================
 * Dashboard CSP
 * ========================================================= */

export const dashboardCspMiddleware =
  (): RequestHandler => {
    return helmet.contentSecurityPolicy(
      {
        useDefaults: true,

        directives: {
          ...cspDirectives,

          scriptSrc: [
            ...cspDirectives.scriptSrc,

            "'unsafe-eval'",
          ],

          connectSrc: [
            ...cspDirectives.connectSrc,

            "https://vitals.vercel-insights.com",
          ],
        },
      }
    );
  };

/* =========================================================
 * Validation
 * ========================================================= */

export const validateCspConfig =
  (): {
    valid: boolean;

    warnings: string[];
  } => {
    const warnings:
      string[] = [];

    if (
      cspDirectives.scriptSrc.includes(
        "'unsafe-inline'"
      )
    ) {
      warnings.push(
        "CSP allows 'unsafe-inline' scripts"
      );
    }

    if (
      cspDirectives.scriptSrc.includes(
        "'unsafe-eval'"
      )
    ) {
      warnings.push(
        "CSP allows 'unsafe-eval'"
      );
    }

    if (
      NODE_ENV ===
        "production" &&
      ENABLE_CSP_REPORT_ONLY
    ) {
      warnings.push(
        "CSP is running in report-only mode in production"
      );
    }

    return {
      valid:
        warnings.length ===
        0,

      warnings,
    };
  };

/* =========================================================
 * CSP Header Builder
 * ========================================================= */

export const buildCspHeader =
  (
    directives: Record<
      string,
      string[] | null
    >
  ): string => {
    return Object.entries(
      directives
    )
      .filter(
        (
          [, value]
        ) => value !== null
      )
      .map(
        ([key, values]) =>
          `${key} ${values?.join(
            " "
          )}`
      )
      .join("; ");
  };

/* =========================================================
 * Export Default CSP Header
 * ========================================================= */

export const DEFAULT_CSP_HEADER =
  buildCspHeader(
    cspDirectives as Record<
      string,
      string[] | null
    >
  );

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  cspMiddleware,

  dynamicCspMiddleware,

  dashboardCspMiddleware,

  apiCspMiddleware,

  securityHeadersMiddleware,

  cspReportHandler,

  validateCspConfig,

  buildCspHeader,

  DEFAULT_CSP_HEADER,
};