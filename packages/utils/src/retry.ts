/* =========================================================
 * AutoCTO Retry Utilities
 * ========================================================= */

import {
  setTimeout as sleep,
} from "node:timers/promises";

/* =========================================================
 * Types
 * ========================================================= */

export interface RetryOptions {
  retries?: number;

  delayMs?: number;

  maxDelayMs?: number;

  factor?: number;

  jitter?: boolean;

  timeoutMs?: number;

  retryCondition?: (
    error: unknown,
    attempt: number
  ) => boolean;

  onRetry?: (
    error: unknown,
    attempt: number,
    delayMs: number
  ) => void | Promise<void>;
}

export interface RetryResult<T> {
  success: boolean;

  data?: T;

  error?: unknown;

  attempts: number;

  durationMs: number;
}

/* =========================================================
 * Constants
 * ========================================================= */

const DEFAULT_RETRIES = 3;

const DEFAULT_DELAY_MS = 1000;

const DEFAULT_MAX_DELAY_MS =
  30000;

const DEFAULT_FACTOR = 2;

/* =========================================================
 * Errors
 * ========================================================= */

export class RetryError extends Error {
  public readonly attempts: number;

  public readonly lastError?: unknown;

  constructor(
    message: string,
    attempts: number,
    lastError?: unknown
  ) {
    super(message);

    this.name = "RetryError";

    this.attempts = attempts;

    this.lastError = lastError;
  }
}

/* =========================================================
 * Helpers
 * ========================================================= */

const calculateDelay = (
  attempt: number,
  options: Required<
    Pick<
      RetryOptions,
      | "delayMs"
      | "factor"
      | "maxDelayMs"
      | "jitter"
    >
  >
): number => {
  const exponentialDelay =
    options.delayMs *
    Math.pow(
      options.factor,
      attempt - 1
    );

  let finalDelay = Math.min(
    exponentialDelay,
    options.maxDelayMs
  );

  if (options.jitter) {
    const jitter =
      Math.random() * 0.3;

    finalDelay =
      finalDelay *
      (1 - jitter);
  }

  return Math.floor(finalDelay);
};

const withTimeout = async <
  T
>(
  promise: Promise<T>,
  timeoutMs: number
): Promise<T> => {
  return Promise.race([
    promise,

    new Promise<T>(
      (_, reject) => {
        const timeout =
          setTimeout(() => {
            reject(
              new Error(
                `Operation timed out after ${timeoutMs}ms`
              )
            );
          }, timeoutMs);

        promise.finally(() => {
          clearTimeout(timeout);
        });
      }
    ),
  ]);
};

/* =========================================================
 * Retry Function
 * ========================================================= */

export const retry = async <
  T
>(
  fn: () => Promise<T>,
  options: RetryOptions = {}
): Promise<T> => {
  const retries =
    options.retries ??
    DEFAULT_RETRIES;

  const delayMs =
    options.delayMs ??
    DEFAULT_DELAY_MS;

  const maxDelayMs =
    options.maxDelayMs ??
    DEFAULT_MAX_DELAY_MS;

  const factor =
    options.factor ??
    DEFAULT_FACTOR;

  const jitter =
    options.jitter ?? true;

  const startedAt =
    Date.now();

  let lastError: unknown;

  for (
    let attempt = 1;
    attempt <= retries + 1;
    attempt++
  ) {
    try {
      const operation =
        fn();

      const result =
        options.timeoutMs
          ? await withTimeout(
              operation,
              options.timeoutMs
            )
          : await operation;

      return result;
    } catch (error) {
      lastError = error;

      const shouldRetry =
        attempt <= retries &&
        (options.retryCondition
          ? options.retryCondition(
              error,
              attempt
            )
          : true);

      if (!shouldRetry) {
        break;
      }

      const waitTime =
        calculateDelay(
          attempt,
          {
            delayMs,
            factor,
            maxDelayMs,
            jitter,
          }
        );

      if (options.onRetry) {
        await options.onRetry(
          error,
          attempt,
          waitTime
        );
      }

      await sleep(waitTime);
    }
  }

  const durationMs =
    Date.now() - startedAt;

  throw new RetryError(
    `Operation failed after ${
      retries + 1
    } attempts (${durationMs}ms)`,
    retries + 1,
    lastError
  );
};

/* =========================================================
 * Safe Retry Wrapper
 * ========================================================= */

export const safeRetry = async <
  T
>(
  fn: () => Promise<T>,
  options: RetryOptions = {}
): Promise<RetryResult<T>> => {
  const startedAt =
    Date.now();

  const retries =
    options.retries ??
    DEFAULT_RETRIES;

  try {
    const data = await retry(
      fn,
      options
    );

    return {
      success: true,

      data,

      attempts: retries + 1,

      durationMs:
        Date.now() -
        startedAt,
    };
  } catch (error) {
    return {
      success: false,

      error,

      attempts: retries + 1,

      durationMs:
        Date.now() -
        startedAt,
    };
  }
};

/* =========================================================
 * Conditional Retry Helpers
 * ========================================================= */

export const retryOnNetworkError =
  (
    error: unknown
  ): boolean => {
    if (
      !(error instanceof Error)
    ) {
      return false;
    }

    const retryableMessages = [
      "ECONNRESET",
      "ETIMEDOUT",
      "ECONNREFUSED",
      "network",
      "timeout",
      "socket hang up",
    ];

    return retryableMessages.some(
      (message) =>
        error.message
          .toLowerCase()
          .includes(
            message.toLowerCase()
          )
    );
  };

export const retryOnRateLimit =
  (
    error: unknown
  ): boolean => {
    if (
      !(error instanceof Error)
    ) {
      return false;
    }

    return (
      error.message.includes(
        "429"
      ) ||
      error.message
        .toLowerCase()
        .includes(
          "rate limit"
        )
    );
  };

export const retryOnServerError =
  (
    error: unknown
  ): boolean => {
    if (
      !(error instanceof Error)
    ) {
      return false;
    }

    return (
      error.message.includes(
        "500"
      ) ||
      error.message.includes(
        "502"
      ) ||
      error.message.includes(
        "503"
      ) ||
      error.message.includes(
        "504"
      )
    );
  };

/* =========================================================
 * Combined Retry Strategy
 * ========================================================= */

export const defaultRetryCondition =
  (
    error: unknown
  ): boolean => {
    return (
      retryOnNetworkError(
        error
      ) ||
      retryOnRateLimit(
        error
      ) ||
      retryOnServerError(
        error
      )
    );
  };

/* =========================================================
 * Polling Helper
 * ========================================================= */

export interface PollOptions {
  intervalMs?: number;

  timeoutMs?: number;

  condition: (
    result: unknown
  ) => boolean;
}

export const poll = async <
  T
>(
  fn: () => Promise<T>,
  options: PollOptions
): Promise<T> => {
  const intervalMs =
    options.intervalMs ??
    1000;

  const timeoutMs =
    options.timeoutMs ??
    60000;

  const startedAt =
    Date.now();

  while (true) {
    const result =
      await fn();

    if (
      options.condition(result)
    ) {
      return result;
    }

    if (
      Date.now() -
        startedAt >
      timeoutMs
    ) {
      throw new Error(
        `Polling timed out after ${timeoutMs}ms`
      );
    }

    await sleep(intervalMs);
  }
};

/* =========================================================
 * Batch Retry
 * ========================================================= */

export const retryAll = async <
  T
>(
  operations: Array<
    () => Promise<T>
  >,
  options?: RetryOptions
): Promise<T[]> => {
  return Promise.all(
    operations.map(
      async (operation) =>
        retry(
          operation,
          options
        )
    )
  );
};