/* =========================================================
 * AutoCTO Date Utilities
 * ========================================================= */

import {
  addDays,
  addHours,
  addMinutes,
  differenceInDays,
  differenceInHours,
  differenceInMilliseconds,
  differenceInMinutes,
  format,
  formatDistanceToNow,
  isAfter,
  isBefore,
  isToday,
  isValid,
  parseISO,
  startOfDay,
  subDays,
} from "date-fns";

/* =========================================================
 * Constants
 * ========================================================= */

export const DEFAULT_DATE_FORMAT =
  "yyyy-MM-dd";

export const DEFAULT_DATETIME_FORMAT =
  "yyyy-MM-dd HH:mm:ss";

export const ISO_DATETIME_FORMAT =
  "yyyy-MM-dd'T'HH:mm:ssXXX";

/* =========================================================
 * Current Time
 * ========================================================= */

export const now = (): Date => {
  return new Date();
};

export const nowIso = (): string => {
  return new Date().toISOString();
};

export const unixTimestamp = (): number => {
  return Date.now();
};

/* =========================================================
 * Parsing
 * ========================================================= */

export const parseDate = (
  value: string
): Date | null => {
  const parsed = parseISO(value);

  return isValid(parsed)
    ? parsed
    : null;
};

export const isValidDate = (
  value: unknown
): boolean => {
  if (
    !(value instanceof Date) &&
    typeof value !== "string"
  ) {
    return false;
  }

  const date =
    value instanceof Date
      ? value
      : parseISO(value);

  return isValid(date);
};

/* =========================================================
 * Formatting
 * ========================================================= */

export const formatDate = (
  date: Date | string,
  dateFormat: string = DEFAULT_DATE_FORMAT
): string => {
  const parsed =
    typeof date === "string"
      ? parseISO(date)
      : date;

  return format(parsed, dateFormat);
};

export const formatDateTime = (
  date: Date | string
): string => {
  return formatDate(
    date,
    DEFAULT_DATETIME_FORMAT
  );
};

export const formatIsoDate = (
  date: Date | string
): string => {
  return formatDate(
    date,
    ISO_DATETIME_FORMAT
  );
};

export const formatRelativeTime = (
  date: Date | string
): string => {
  const parsed =
    typeof date === "string"
      ? parseISO(date)
      : date;

  return formatDistanceToNow(parsed, {
    addSuffix: true,
  });
};

/* =========================================================
 * Comparisons
 * ========================================================= */

export const isFutureDate = (
  date: Date | string
): boolean => {
  const parsed =
    typeof date === "string"
      ? parseISO(date)
      : date;

  return isAfter(parsed, new Date());
};

export const isPastDate = (
  date: Date | string
): boolean => {
  const parsed =
    typeof date === "string"
      ? parseISO(date)
      : date;

  return isBefore(parsed, new Date());
};

export const isTodayDate = (
  date: Date | string
): boolean => {
  const parsed =
    typeof date === "string"
      ? parseISO(date)
      : date;

  return isToday(parsed);
};

/* =========================================================
 * Differences
 * ========================================================= */

export const diffInMilliseconds = (
  start: Date | string,
  end: Date | string
): number => {
  const startDate =
    typeof start === "string"
      ? parseISO(start)
      : start;

  const endDate =
    typeof end === "string"
      ? parseISO(end)
      : end;

  return differenceInMilliseconds(
    endDate,
    startDate
  );
};

export const diffInMinutes = (
  start: Date | string,
  end: Date | string
): number => {
  const startDate =
    typeof start === "string"
      ? parseISO(start)
      : start;

  const endDate =
    typeof end === "string"
      ? parseISO(end)
      : end;

  return differenceInMinutes(
    endDate,
    startDate
  );
};

export const diffInHours = (
  start: Date | string,
  end: Date | string
): number => {
  const startDate =
    typeof start === "string"
      ? parseISO(start)
      : start;

  const endDate =
    typeof end === "string"
      ? parseISO(end)
      : end;

  return differenceInHours(
    endDate,
    startDate
  );
};

export const diffInDays = (
  start: Date | string,
  end: Date | string
): number => {
  const startDate =
    typeof start === "string"
      ? parseISO(start)
      : start;

  const endDate =
    typeof end === "string"
      ? parseISO(end)
      : end;

  return differenceInDays(
    endDate,
    startDate
  );
};

/* =========================================================
 * Manipulation
 * ========================================================= */

export const addMinutesToDate = (
  date: Date | string,
  minutes: number
): Date => {
  const parsed =
    typeof date === "string"
      ? parseISO(date)
      : date;

  return addMinutes(parsed, minutes);
};

export const addHoursToDate = (
  date: Date | string,
  hours: number
): Date => {
  const parsed =
    typeof date === "string"
      ? parseISO(date)
      : date;

  return addHours(parsed, hours);
};

export const addDaysToDate = (
  date: Date | string,
  days: number
): Date => {
  const parsed =
    typeof date === "string"
      ? parseISO(date)
      : date;

  return addDays(parsed, days);
};

export const subtractDaysFromDate = (
  date: Date | string,
  days: number
): Date => {
  const parsed =
    typeof date === "string"
      ? parseISO(date)
      : date;

  return subDays(parsed, days);
};

/* =========================================================
 * Boundaries
 * ========================================================= */

export const startOfCurrentDay = (): Date => {
  return startOfDay(new Date());
};

/* =========================================================
 * Duration Formatting
 * ========================================================= */

export const formatDuration = (
  milliseconds: number
): string => {
  const seconds = Math.floor(
    milliseconds / 1000
  );

  const minutes = Math.floor(
    seconds / 60
  );

  const hours = Math.floor(
    minutes / 60
  );

  const remainingMinutes =
    minutes % 60;

  const remainingSeconds =
    seconds % 60;

  if (hours > 0) {
    return `${hours}h ${remainingMinutes}m`;
  }

  if (minutes > 0) {
    return `${minutes}m ${remainingSeconds}s`;
  }

  return `${remainingSeconds}s`;
};

/* =========================================================
 * Expiration Helpers
 * ========================================================= */

export const hasExpired = (
  expiresAt: Date | string
): boolean => {
  return isPastDate(expiresAt);
};

export const expiresIn = (
  expiresAt: Date | string
): string => {
  return formatRelativeTime(expiresAt);
};

/* =========================================================
 * Workflow Helpers
 * ========================================================= */

export const calculateExecutionDuration = (
  startedAt: string,
  completedAt?: string
): number => {
  const start = parseISO(startedAt);

  const end = completedAt
    ? parseISO(completedAt)
    : new Date();

  return differenceInMilliseconds(
    end,
    start
  );
};

export const executionDurationLabel = (
  startedAt: string,
  completedAt?: string
): string => {
  return formatDuration(
    calculateExecutionDuration(
      startedAt,
      completedAt
    )
  );
};