/* =========================================================
 * AutoCTO AI Retry Utilities
 * ========================================================= */

import pRetry, {
  AbortError,
  type FailedAttemptError,
} from "p-retry";

import {
  logger,
} from "@autocto/logger";

import {
  trackApiRequest,
} from "@autocto/telemetry";

/* =========================================================
 * Types
 * ========================================================= */

export interface AiRetryOptions {
  retries?: number;

  factor?: number;

  minTimeout?: number;

  maxTimeout?: number;

  randomize?: boolean;

  operationName?: string;

  provider?: string;

  abortOn?: (
    error: unknown
  ) => boolean;
}

export interface RetryExecutionResult<
  T,
> {
  data: T;

  attempts: number;

  durationMs: number;
}

/* =========================================================
 * Constants
 * ========================================================= */

const DEFAULT_RETRIES =
  Number(
    process.env
      .AI_RETRY_ATTEMPTS ??
      3
  );

const DEFAULT_MIN_TIMEOUT =
  Number(
    process.env
      .AI_RETRY_MIN_TIMEOUT ??
      1000
  );

const DEFAULT_MAX_TIMEOUT =
  Number(
    process.env
      .AI_RETRY_MAX_TIMEOUT ??
      15000
  );

/* =========================================================
 * Retryable Errors
 * ========================================================= */

const RETRYABLE_PATTERNS =
  [
    "timeout",
    "rate limit",
    "429",
    "500",
    "502",
    "503",
    "504",
    "network",
    "connection",
    "socket hang up",
    "temporarily unavailable",
    "overloaded",
    "econnreset",
    "etimedout",
    "service unavailable",
  ];

/* =========================================================
 * Helpers
 * ========================================================= */

export const isRetryableError =
  (
    error: unknown
  ): boolean => {
    if (
      !(error instanceof Error)
    ) {
      return false;
    }

    const message =
      error.message.toLowerCase();

    return RETRYABLE_PATTERNS.some(
      (pattern) =>
        message.includes(
          pattern
        )
    );
  };

export const isAbortableError =
  (
    error: unknown
  ): boolean => {
    if (
      !(error instanceof Error)
    ) {
      return false;
    }

    const message =
      error.message.toLowerCase();

    return (
      message.includes(
        "invalid api key"
      ) ||
      message.includes(
        "authentication"
      ) ||
      message.includes(
        "unauthorized"
      ) ||
      message.includes(
        "forbidden"
      ) ||
      message.includes(
        "invalid request"
      )
    );
  };

/* =========================================================
 * Retry Wrapper
 * ========================================================= */

export const withAiRetry =
  async <
    T,
  >(
    operation: () => Promise<T>,
    options: AiRetryOptions = {}
  ): Promise<
    RetryExecutionResult<T>
  > => {
    const startedAt =
      performance.now();

    let attempts = 0;

    try {
      const data =
        await pRetry(
          async () => {
            attempts++;

            try {
              return await operation();
            } catch (error) {
              /**
               * Abort Conditions
               */

              if (
                options.abortOn?.(
                  error
                )
              ) {
                throw new AbortError(
                  String(
                    error
                  )
                );
              }

              if (
                isAbortableError(
                  error
                )
              ) {
                throw new AbortError(
                  error instanceof
                  Error
                    ? error.message
                    : "Non-retryable AI error"
                );
              }

              if (
                !isRetryableError(
                  error
                )
              ) {
                throw new AbortError(
                  error instanceof
                  Error
                    ? error.message
                    : "Unknown non-retryable error"
                );
              }

              throw error;
            }
          },
          {
            retries:
              options.retries ??
              DEFAULT_RETRIES,

            factor:
              options.factor ??
              2,

            minTimeout:
              options.minTimeout ??
              DEFAULT_MIN_TIMEOUT,

            maxTimeout:
              options.maxTimeout ??
              DEFAULT_MAX_TIMEOUT,

            randomize:
              options.randomize ??
              true,

            onFailedAttempt:
              (
                error: FailedAttemptError
              ) => {
                logger.warn({
                  message:
                    "AI retry attempt failed",

                  operation:
                    options.operationName,

                  provider:
                    options.provider,

                  attemptNumber:
                    error.attemptNumber,

                  retriesLeft:
                    error.retriesLeft,

                  error:
                    error.message,
                });
              },
          }
        );

      const durationMs =
        performance.now() -
        startedAt;

      trackApiRequest(
        options.provider ??
          "AI",
        options.operationName ??
          "retry-operation",
        200,
        durationMs
      );

      logger.info({
        message:
          "AI retry operation completed",

        operation:
          options.operationName,

        provider:
          options.provider,

        attempts,

        durationMs,
      });

      return {
        data,

        attempts,

        durationMs,
      };
    } catch (error) {
      logger.error({
        message:
          "AI retry operation failed",

        operation:
          options.operationName,

        provider:
          options.provider,

        attempts,

        error,
      });

      throw error;
    }
  };

/* =========================================================
 * Fallback Provider Retry
 * ========================================================= */

export const withFallbackProviders =
  async <
    T,
  >(
    providers: Array<{
      name: string;

      execute: () => Promise<T>;
    }>
  ): Promise<{
    data: T;

    provider: string;
  }> => {
    let lastError: unknown;

    for (const provider of providers) {
      try {
        logger.info({
          message:
            "Attempting AI provider fallback",

          provider:
            provider.name,
        });

        const result =
          await provider.execute();

        return {
          data: result,

          provider:
            provider.name,
        };
      } catch (error) {
        lastError = error;

        logger.warn({
          message:
            "AI provider failed, falling back",

          provider:
            provider.name,

          error,
        });
      }
    }

    throw lastError;
  };

/* =========================================================
 * Timeout Wrapper
 * ========================================================= */

export const withTimeout =
  async <
    T,
  >(
    operation: Promise<T>,
    timeoutMs = 30000
  ): Promise<T> => {
    let timeoutId:
      | NodeJS.Timeout
      | undefined;

    const timeoutPromise =
      new Promise<never>(
        (
          _resolve,
          reject
        ) => {
          timeoutId =
            setTimeout(
              () => {
                reject(
                  new Error(
                    `Operation timed out after ${timeoutMs}ms`
                  )
                );
              },
              timeoutMs
            );
        }
      );

    try {
      return await Promise.race(
        [
          operation,
          timeoutPromise,
        ]
      );
    } finally {
      if (
        timeoutId
      ) {
        clearTimeout(
          timeoutId
        );
      }
    }
  };

/* =========================================================
 * Circuit Breaker
 * ========================================================= */

interface CircuitBreakerState {
  failures: number;

  lastFailureAt?: number;

  open: boolean;
}

const circuitBreakers =
  new Map<
    string,
    CircuitBreakerState
  >();

export const withCircuitBreaker =
  async <
    T,
  >(
    key: string,
    operation: () => Promise<T>,
    options: {
      maxFailures?: number;

      resetTimeoutMs?: number;
    } = {}
  ): Promise<T> => {
    const maxFailures =
      options.maxFailures ??
      5;

    const resetTimeoutMs =
      options.resetTimeoutMs ??
      60000;

    const state =
      circuitBreakers.get(
        key
      ) ?? {
        failures: 0,

        open: false,
      };

    /**
     * Open Circuit
     */

    if (
      state.open &&
      state.lastFailureAt
    ) {
      const elapsed =
        Date.now() -
        state.lastFailureAt;

      if (
        elapsed <
        resetTimeoutMs
      ) {
        throw new Error(
          `Circuit breaker open for ${key}`
        );
      }

      /**
       * Half Open
       */

      state.open = false;

      state.failures = 0;
    }

    try {
      const result =
        await operation();

      circuitBreakers.set(
        key,
        {
          failures: 0,

          open: false,
        }
      );

      return result;
    } catch (error) {
      state.failures++;

      state.lastFailureAt =
        Date.now();

      if (
        state.failures >=
        maxFailures
      ) {
        state.open = true;

        logger.error({
          message:
            "Circuit breaker opened",

          key,

          failures:
            state.failures,
        });
      }

      circuitBreakers.set(
        key,
        state
      );

      throw error;
    }
  };

/* =========================================================
 * Exponential Backoff
 * ========================================================= */

export const calculateBackoff =
  (
    attempt: number,
    baseDelayMs = 1000,
    factor = 2,
    maxDelayMs = 30000
  ): number => {
    const delay =
      baseDelayMs *
      Math.pow(
        factor,
        attempt - 1
      );

    return Math.min(
      delay,
      maxDelayMs
    );
  };

export const sleep = (
  ms: number
): Promise<void> => {
  return new Promise(
    (
      resolve
    ) => {
      setTimeout(
        resolve,
        ms
      );
    }
  );
};

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  withAiRetry,

  withFallbackProviders,

  withTimeout,

  withCircuitBreaker,

  isRetryableError,

  isAbortableError,

  calculateBackoff,

  sleep,
};