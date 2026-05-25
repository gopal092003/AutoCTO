/* =========================================================
 * AutoCTO String Utilities
 * ========================================================= */

import { customAlphabet } from "nanoid";

/* =========================================================
 * Constants
 * ========================================================= */

const slugifyRegex =
  /[^a-z0-9]+/g;

const whitespaceRegex = /\s+/g;

const alphaNumeric =
  "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz";

/* =========================================================
 * Generators
 * ========================================================= */

const nanoid =
  customAlphabet(alphaNumeric, 16);

export const generateId = (): string => {
  return nanoid();
};

export const generateShortId = (): string => {
  return customAlphabet(
    alphaNumeric,
    8
  )();
};

export const generateSlug = (
  value: string
): string => {
  return value
    .trim()
    .toLowerCase()
    .replace(slugifyRegex, "-")
    .replace(/^-+|-+$/g, "");
};

/* =========================================================
 * Case Conversion
 * ========================================================= */

export const capitalize = (
  value: string
): string => {
  if (!value) {
    return "";
  }

  return (
    value.charAt(0).toUpperCase() +
    value.slice(1)
  );
};

export const toTitleCase = (
  value: string
): string => {
  return value
    .split(" ")
    .map(capitalize)
    .join(" ");
};

export const toCamelCase = (
  value: string
): string => {
  return value
    .toLowerCase()
    .replace(
      /[-_\s]+(.)?/g,
      (_, char: string) =>
        char
          ? char.toUpperCase()
          : ""
    );
};

export const toKebabCase = (
  value: string
): string => {
  return value
    .replace(
      /([a-z])([A-Z])/g,
      "$1-$2"
    )
    .replace(whitespaceRegex, "-")
    .toLowerCase();
};

export const toSnakeCase = (
  value: string
): string => {
  return value
    .replace(
      /([a-z])([A-Z])/g,
      "$1_$2"
    )
    .replace(whitespaceRegex, "_")
    .toLowerCase();
};

/* =========================================================
 * Validation
 * ========================================================= */

export const isEmptyString = (
  value?: string | null
): boolean => {
  return !value || value.trim() === "";
};

export const isEmail = (
  value: string
): boolean => {
  const emailRegex =
    /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

  return emailRegex.test(value);
};

export const isUrl = (
  value: string
): boolean => {
  try {
    new URL(value);

    return true;
  } catch {
    return false;
  }
};

export const isUuid = (
  value: string
): boolean => {
  const uuidRegex =
    /^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;

  return uuidRegex.test(value);
};

/* =========================================================
 * Formatting
 * ========================================================= */

export const truncate = (
  value: string,
  maxLength: number,
  suffix = "..."
): string => {
  if (
    value.length <= maxLength
  ) {
    return value;
  }

  return (
    value.slice(
      0,
      maxLength - suffix.length
    ) + suffix
  );
};

export const truncateMiddle = (
  value: string,
  maxLength: number
): string => {
  if (
    value.length <= maxLength
  ) {
    return value;
  }

  const half = Math.floor(
    (maxLength - 3) / 2
  );

  return `${value.slice(
    0,
    half
  )}...${value.slice(-half)}`;
};

export const maskString = (
  value: string,
  visibleStart = 2,
  visibleEnd = 2
): string => {
  if (
    value.length <=
    visibleStart + visibleEnd
  ) {
    return value;
  }

  const maskedLength =
    value.length -
    visibleStart -
    visibleEnd;

  return `${value.slice(
    0,
    visibleStart
  )}${"*".repeat(
    maskedLength
  )}${value.slice(-visibleEnd)}`;
};

export const normalizeWhitespace = (
  value: string
): string => {
  return value
    .trim()
    .replace(/\s+/g, " ");
};

/* =========================================================
 * Arrays & Joining
 * ========================================================= */

export const joinNonEmpty = (
  values: Array<
    string | null | undefined
  >,
  separator = ", "
): string => {
  return values
    .filter(
      (
        value
      ): value is string =>
        Boolean(
          value &&
            value.trim()
        )
    )
    .join(separator);
};

/* =========================================================
 * Random Generators
 * ========================================================= */

export const randomString = (
  length = 16
): string => {
  return customAlphabet(
    alphaNumeric,
    length
  )();
};

export const randomHex = (
  length = 8
): string => {
  const chars =
    "abcdef0123456789";

  return customAlphabet(
    chars,
    length
  )();
};

/* =========================================================
 * Parsing
 * ========================================================= */

export const safeJsonParse = <
  T = unknown
>(
  value: string,
  fallback?: T
): T | undefined => {
  try {
    return JSON.parse(value) as T;
  } catch {
    return fallback;
  }
};

export const safeStringify = (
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
    return "";
  }
};

/* =========================================================
 * Token & AI Helpers
 * ========================================================= */

export const estimateTokenCount = (
  text: string
): number => {
  return Math.ceil(
    text.length / 4
  );
};

export const trimPrompt = (
  prompt: string,
  maxTokens: number
): string => {
  const estimated =
    estimateTokenCount(prompt);

  if (
    estimated <= maxTokens
  ) {
    return prompt;
  }

  const allowedChars =
    maxTokens * 4;

  return truncate(
    prompt,
    allowedChars
  );
};

/* =========================================================
 * CLI / Terminal Helpers
 * ========================================================= */

export const stripAnsi = (
  value: string
): string => {
  return value.replace(
    /\u001b\[[0-9;]*m/g,
    ""
  );
};

export const indent = (
  value: string,
  spaces = 2
): string => {
  const prefix =
    " ".repeat(spaces);

  return value
    .split("\n")
    .map(
      (line) =>
        `${prefix}${line}`
    )
    .join("\n");
};

/* =========================================================
 * Security Helpers
 * ========================================================= */

export const sanitizeFilename = (
  filename: string
): string => {
  return filename.replace(
    /[^a-zA-Z0-9._-]/g,
    "_"
  );
};

export const sanitizePath = (
  path: string
): string => {
  return path
    .replace(/\.\./g, "")
    .replace(/\/+/g, "/");
};

export const removeNullBytes = (
  value: string
): string => {
  return value.replace(
    /\0/g,
    ""
  );
};