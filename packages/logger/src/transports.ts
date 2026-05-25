/* =========================================================
 * AutoCTO Logger Formatters
 * ========================================================= */

import type {
  LogContext,
} from "./logger";

/* =========================================================
 * Types
 * ========================================================= */

export interface FormattedError {
  name: string;

  message: string;

  stack?: string;

  code?: string;

  cause?: unknown;
}

export interface HttpLogMetadata {
  method: string;

  path: string;

  statusCode: number;

  durationMs: number;

  userAgent?: string;

  ipAddress?: string;

  requestSizeBytes?: number;

  responseSizeBytes?: number;
}

/* =========================================================
 * Error Formatter
 * ========================================================= */

export const formatError = (
  error: unknown
): FormattedError => {
  if (
    error instanceof Error
  ) {
    return {
      name: error.name,

      message:
        error.message,

      stack: error.stack,

      ...((
        error as {
          code?: string;
        }
      ).code && {
        code: (
          error as {
            code?: string;
          }
        ).code,
      }),

      ...((
        error as {
          cause?: unknown;
        }
      ).cause && {
        cause: (
          error as {
            cause?: unknown;
          }
        ).cause,
      }),
    };
  }

  return {
    name: "UnknownError",

    message:
      typeof error ===
      "string"
        ? error
        : JSON.stringify(
            error
          ),
  };
};

/* =========================================================
 * Context Formatter
 * ========================================================= */

export const formatContext = (
  context?: LogContext
): Record<
  string,
  unknown
> => {
  if (!context) {
    return {};
  }

  return Object.entries(
    context
  ).reduce<
    Record<string, unknown>
  >((acc, [key, value]) => {
    if (
      value !== undefined &&
      value !== null
    ) {
      acc[key] = value;
    }

    return acc;
  }, {});
};

/* =========================================================
 * HTTP Formatter
 * ========================================================= */

export const formatHttpLog = (
  metadata: HttpLogMetadata
): Record<
  string,
  unknown
> => {
  return {
    http: {
      method:
        metadata.method,

      path: metadata.path,

      statusCode:
        metadata.statusCode,

      durationMs:
        metadata.durationMs,

      userAgent:
        metadata.userAgent,

      ipAddress:
        metadata.ipAddress,

      requestSizeBytes:
        metadata.requestSizeBytes,

      responseSizeBytes:
        metadata.responseSizeBytes,
    },
  };
};

/* =========================================================
 * Duration Formatter
 * ========================================================= */

export const formatDuration = (
  milliseconds: number
): string => {
  if (
    milliseconds < 1000
  ) {
    return `${milliseconds.toFixed(
      2
    )}ms`;
  }

  const seconds =
    milliseconds / 1000;

  if (seconds < 60) {
    return `${seconds.toFixed(
      2
    )}s`;
  }

  const minutes =
    Math.floor(
      seconds / 60
    );

  const remainingSeconds =
    seconds % 60;

  return `${minutes}m ${remainingSeconds.toFixed(
    0
  )}s`;
};

/* =========================================================
 * Bytes Formatter
 * ========================================================= */

export const formatBytes = (
  bytes: number
): string => {
  if (bytes === 0) {
    return "0 B";
  }

  const units = [
    "B",
    "KB",
    "MB",
    "GB",
    "TB",
  ];

  const index = Math.floor(
    Math.log(bytes) /
      Math.log(1024)
  );

  const size =
    bytes /
    Math.pow(1024, index);

  return `${size.toFixed(
    2
  )} ${units[index]}`;
};

/* =========================================================
 * Cost Formatter
 * ========================================================= */

export const formatCost = (
  amount: number,
  currency = "USD"
): string => {
  return new Intl.NumberFormat(
    "en-US",
    {
      style: "currency",

      currency,

      minimumFractionDigits: 4,

      maximumFractionDigits: 4,
    }
  ).format(amount);
};

/* =========================================================
 * Token Formatter
 * ========================================================= */

export const formatTokens = (
  tokens: number
): string => {
  if (tokens < 1000) {
    return `${tokens} tokens`;
  }

  if (tokens < 1000000) {
    return `${(
      tokens / 1000
    ).toFixed(1)}K tokens`;
  }

  return `${(
    tokens / 1000000
  ).toFixed(1)}M tokens`;
};

/* =========================================================
 * ANSI Color Helpers
 * ========================================================= */

const ANSI = {
  reset: "\x1b[0m",

  red: "\x1b[31m",

  green: "\x1b[32m",

  yellow: "\x1b[33m",

  blue: "\x1b[34m",

  magenta: "\x1b[35m",

  cyan: "\x1b[36m",

  gray: "\x1b[90m",
} as const;

export const colorize = (
  value: string,
  color: keyof typeof ANSI
): string => {
  return `${ANSI[color]}${value}${ANSI.reset}`;
};

/* =========================================================
 * Log Level Colors
 * ========================================================= */

export const colorizeLogLevel = (
  level: string
): string => {
  switch (
    level.toUpperCase()
  ) {
    case "ERROR":
      return colorize(
        level,
        "red"
      );

    case "WARN":
      return colorize(
        level,
        "yellow"
      );

    case "INFO":
      return colorize(
        level,
        "green"
      );

    case "DEBUG":
      return colorize(
        level,
        "cyan"
      );

    case "TRACE":
      return colorize(
        level,
        "gray"
      );

    default:
      return level;
  }
};

/* =========================================================
 * Timestamp Formatter
 * ========================================================= */

export const formatTimestamp = (
  date: Date = new Date()
): string => {
  return date.toISOString();
};

/* =========================================================
 * Safe JSON Formatter
 * ========================================================= */

export const safeJsonFormat = (
  value: unknown,
  spacing = 2
): string => {
  try {
    return JSON.stringify(
      value,
      null,
      spacing
    );
  } catch {
    return "[Unserializable]";
  }
};

/* =========================================================
 * Sanitization
 * ========================================================= */

const SENSITIVE_KEYS = [
  "password",
  "token",
  "accessToken",
  "refreshToken",
  "authorization",
  "cookie",
  "secret",
  "apiKey",
  "privateKey",
];

export const sanitizeMetadata = (
  metadata?: Record<
    string,
    unknown
  >
): Record<
  string,
  unknown
> => {
  if (!metadata) {
    return {};
  }

  return Object.entries(
    metadata
  ).reduce<
    Record<string, unknown>
  >((acc, [key, value]) => {
    const isSensitive =
      SENSITIVE_KEYS.some(
        (
          sensitiveKey
        ) =>
          key
            .toLowerCase()
            .includes(
              sensitiveKey.toLowerCase()
            )
      );

    acc[key] = isSensitive
      ? "[REDACTED]"
      : value;

    return acc;
  }, {});
};

/* =========================================================
 * Compact Formatter
 * ========================================================= */

export const compactLog = (
  message: string,
  metadata?: Record<
    string,
    unknown
  >
): string => {
  if (
    !metadata ||
    Object.keys(metadata)
      .length === 0
  ) {
    return message;
  }

  return `${message} ${safeJsonFormat(
    metadata,
    0
  )}`;
};