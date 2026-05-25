/* =========================================================
 * AutoCTO Security Sanitizer Utilities
 * ========================================================= */

import {
  logger,
} from "@autocto/logger";

/* =========================================================
 * Constants
 * ========================================================= */

const ANSI_REGEX =
  /\u001b\[[0-9;]*m/g;

const NULL_BYTE_REGEX =
  /\0/g;

const PATH_TRAVERSAL_REGEX =
  /\.\.(\/|\\)/g;

const MULTIPLE_SLASH_REGEX =
  /\/{2,}/g;

const HTML_TAG_REGEX =
  /<[^>]*>/g;

const SCRIPT_TAG_REGEX =
  /<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>/gi;

const SQL_INJECTION_REGEX =
  /(\b(SELECT|INSERT|UPDATE|DELETE|DROP|UNION|ALTER|CREATE|EXEC)\b)/gi;

const COMMAND_INJECTION_REGEX =
  /[;&|`$<>]/g;

const SECRET_PATTERNS = [
  /sk-[a-zA-Z0-9]{20,}/g,
  /AIza[0-9A-Za-z-_]{35}/g,
  /ghp_[A-Za-z0-9]{36}/g,
  /github_pat_[A-Za-z0-9_]{80,}/g,
  /xox[baprs]-[A-Za-z0-9-]+/g,
];

/* =========================================================
 * Types
 * ========================================================= */

export interface SanitizationOptions {
  trim?: boolean;

  removeHtml?: boolean;

  removeScripts?: boolean;

  removeAnsi?: boolean;

  removeNullBytes?: boolean;

  normalizeWhitespace?: boolean;

  maxLength?: number;
}

export interface SecretScanResult {
  detected: boolean;

  matches: string[];
}

export interface ValidationResult {
  valid: boolean;

  reason?: string;
}

/* =========================================================
 * String Sanitization
 * ========================================================= */

export const sanitizeString = (
  value: string,
  options: SanitizationOptions = {}
): string => {
  let sanitized = value;

  if (
    options.removeNullBytes !==
    false
  ) {
    sanitized =
      sanitized.replace(
        NULL_BYTE_REGEX,
        ""
      );
  }

  if (
    options.removeAnsi !==
    false
  ) {
    sanitized =
      sanitized.replace(
        ANSI_REGEX,
        ""
      );
  }

  if (
    options.removeScripts !==
    false
  ) {
    sanitized =
      sanitized.replace(
        SCRIPT_TAG_REGEX,
        ""
      );
  }

  if (
    options.removeHtml
  ) {
    sanitized =
      sanitized.replace(
        HTML_TAG_REGEX,
        ""
      );
  }

  if (
    options.normalizeWhitespace
  ) {
    sanitized =
      sanitized.replace(
        /\s+/g,
        " "
      );
  }

  if (
    options.trim !== false
  ) {
    sanitized =
      sanitized.trim();
  }

  if (
    options.maxLength &&
    sanitized.length >
      options.maxLength
  ) {
    sanitized =
      sanitized.slice(
        0,
        options.maxLength
      );
  }

  return sanitized;
};

/* =========================================================
 * Filename Sanitization
 * ========================================================= */

export const sanitizeFilename = (
  filename: string
): string => {
  return sanitizeString(
    filename
  )
    .replace(
      /[^a-zA-Z0-9._-]/g,
      "_"
    )
    .replace(
      /^_+/,
      ""
    )
    .slice(0, 255);
};

/* =========================================================
 * Path Sanitization
 * ========================================================= */

export const sanitizePath = (
  path: string
): string => {
  return sanitizeString(
    path
  )
    .replace(
      PATH_TRAVERSAL_REGEX,
      ""
    )
    .replace(
      MULTIPLE_SLASH_REGEX,
      "/"
    )
    .replace(
      /\\/g,
      "/"
    );
};

export const validateSafePath = (
  path: string
): ValidationResult => {
  if (
    PATH_TRAVERSAL_REGEX.test(
      path
    )
  ) {
    return {
      valid: false,

      reason:
        "Path traversal detected",
    };
  }

  if (
    path.includes("\0")
  ) {
    return {
      valid: false,

      reason:
        "Null byte detected",
    };
  }

  return {
    valid: true,
  };
};

/* =========================================================
 * HTML Sanitization
 * ========================================================= */

export const stripHtml = (
  html: string
): string => {
  return html.replace(
    HTML_TAG_REGEX,
    ""
  );
};

export const removeScripts = (
  html: string
): string => {
  return html.replace(
    SCRIPT_TAG_REGEX,
    ""
  );
};

/* =========================================================
 * SQL Injection Protection
 * ========================================================= */

export const detectSqlInjection =
  (
    value: string
  ): ValidationResult => {
    if (
      SQL_INJECTION_REGEX.test(
        value
      )
    ) {
      return {
        valid: false,

        reason:
          "Potential SQL injection detected",
      };
    }

    return {
      valid: true,
    };
  };

/* =========================================================
 * Command Injection Protection
 * ========================================================= */

export const detectCommandInjection =
  (
    value: string
  ): ValidationResult => {
    if (
      COMMAND_INJECTION_REGEX.test(
        value
      )
    ) {
      return {
        valid: false,

        reason:
          "Potential command injection detected",
      };
    }

    return {
      valid: true,
    };
  };

/* =========================================================
 * Secret Scanning
 * ========================================================= */

export const scanForSecrets = (
  content: string
): SecretScanResult => {
  const matches: string[] =
    [];

  for (const pattern of SECRET_PATTERNS) {
    const found =
      content.match(pattern);

    if (found) {
      matches.push(...found);
    }
  }

  return {
    detected:
      matches.length > 0,

    matches,
  };
};

export const redactSecrets = (
  content: string
): string => {
  let sanitized = content;

  for (const pattern of SECRET_PATTERNS) {
    sanitized =
      sanitized.replace(
        pattern,
        "[REDACTED_SECRET]"
      );
  }

  return sanitized;
};

/* =========================================================
 * Environment Variable Sanitization
 * ========================================================= */

export const sanitizeEnvValue = (
  value: string
): string => {
  return sanitizeString(
    value,
    {
      removeAnsi: true,

      removeNullBytes: true,

      trim: true,
    }
  );
};

/* =========================================================
 * JSON Sanitization
 * ========================================================= */

export const sanitizeObject = <
  T extends Record<
    string,
    unknown
  >
>(
  obj: T
): T => {
  const sanitized =
    structuredClone(obj);

  const recursiveSanitize = (
    value: unknown
  ): unknown => {
    if (
      typeof value ===
      "string"
    ) {
      return sanitizeString(
        redactSecrets(value)
      );
    }

    if (
      Array.isArray(value)
    ) {
      return value.map(
        recursiveSanitize
      );
    }

    if (
      value &&
      typeof value ===
        "object"
    ) {
      return Object.entries(
        value
      ).reduce<
        Record<
          string,
          unknown
        >
      >(
        (
          acc,
          [key, val]
        ) => {
          acc[key] =
            recursiveSanitize(
              val
            );

          return acc;
        },
        {}
      );
    }

    return value;
  };

  return recursiveSanitize(
    sanitized
  ) as T;
};

/* =========================================================
 * URL Sanitization
 * ========================================================= */

export const sanitizeUrl = (
  value: string
): string => {
  try {
    const url = new URL(
      value
    );

    url.username = "";

    url.password = "";

    return url.toString();
  } catch {
    return "";
  }
};

export const validateHttpUrl = (
  value: string
): ValidationResult => {
  try {
    const url = new URL(
      value
    );

    if (
      url.protocol !==
        "http:" &&
      url.protocol !==
        "https:"
    ) {
      return {
        valid: false,

        reason:
          "Only HTTP/HTTPS URLs are allowed",
      };
    }

    return {
      valid: true,
    };
  } catch {
    return {
      valid: false,

      reason:
        "Invalid URL format",
    };
  }
};

/* =========================================================
 * Header Sanitization
 * ========================================================= */

export const sanitizeHeaders = (
  headers: Record<
    string,
    string
  >
): Record<
  string,
  string
> => {
  return Object.entries(
    headers
  ).reduce<
    Record<
      string,
      string
    >
  >(
    (
      acc,
      [key, value]
    ) => {
      acc[
        sanitizeString(key)
      ] = sanitizeString(
        redactSecrets(
          value
        )
      );

      return acc;
    },
    {}
  );
};

/* =========================================================
 * Input Validation
 * ========================================================= */

export const validateSafeInput =
  (
    value: string
  ): ValidationResult => {
    const checks = [
      detectSqlInjection(
        value
      ),

      detectCommandInjection(
        value
      ),

      validateSafePath(
        value
      ),
    ];

    const failed =
      checks.find(
        (check) =>
          !check.valid
      );

    if (failed) {
      logger.warn({
        message:
          "Unsafe input detected",

        reason:
          failed.reason,
      });

      return failed;
    }

    return {
      valid: true,
    };
  };

/* =========================================================
 * Prompt Sanitization
 * ========================================================= */

export const sanitizePrompt = (
  prompt: string
): string => {
  return sanitizeString(
    redactSecrets(prompt),
    {
      removeNullBytes: true,

      removeAnsi: true,

      trim: true,
    }
  );
};

/* =========================================================
 * Markdown Sanitization
 * ========================================================= */

export const sanitizeMarkdown =
  (
    markdown: string
  ): string => {
    return removeScripts(
      sanitizeString(
        markdown,
        {
          removeNullBytes:
            true,

          removeAnsi: true,
        }
      )
    );
  };

/* =========================================================
 * Audit Safe Serialization
 * ========================================================= */

export const safeSerialize = (
  value: unknown
): string => {
  try {
    return JSON.stringify(
      sanitizeObject({
        value,
      }),
      null,
      2
    );
  } catch {
    return "[UNSERIALIZABLE]";
  }
};