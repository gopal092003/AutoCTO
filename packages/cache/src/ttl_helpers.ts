/* =========================================================
 * AutoCTO Cache TTL Helpers
 * ========================================================= */

import {
  logger,
} from "@autocto/logger";

import {
  cacheDelete,
  cacheGet,
  cacheSet,
  cacheTtl,
} from "./redis";

/* =========================================================
 * Constants
 * ========================================================= */

export const TTL = {
  /**
   * Seconds
   */

  SECOND: 1,

  MINUTE: 60,

  HOUR: 60 * 60,

  DAY: 60 * 60 * 24,

  WEEK: 60 * 60 * 24 * 7,

  MONTH:
    60 *
    60 *
    24 *
    30,
} as const;

/* =========================================================
 * Predefined TTL Policies
 * ========================================================= */

export const CACHE_TTL = {
  /**
   * Authentication
   */

  SESSION:
    TTL.DAY * 7,

  ACCESS_TOKEN:
    TTL.HOUR,

  REFRESH_TOKEN:
    TTL.DAY * 30,

  OTP: TTL.MINUTE * 5,

  RATE_LIMIT:
    TTL.MINUTE,

  /**
   * Users
   */

  USER_PROFILE:
    TTL.MINUTE * 15,

  USER_PERMISSIONS:
    TTL.MINUTE * 10,

  ORGANIZATION:
    TTL.MINUTE * 30,

  /**
   * Projects
   */

  PROJECT:
    TTL.MINUTE * 15,

  PROJECT_LIST:
    TTL.MINUTE * 5,

  /**
   * Workflows
   */

  WORKFLOW:
    TTL.MINUTE * 10,

  WORKFLOW_EXECUTION:
    TTL.MINUTE * 2,

  /**
   * AI & Agents
   */

  AI_RESPONSE:
    TTL.HOUR,

  AGENT_RESULT:
    TTL.MINUTE * 30,

  TOKEN_USAGE:
    TTL.MINUTE * 5,

  /**
   * Deployments
   */

  DEPLOYMENT:
    TTL.MINUTE * 5,

  DEPLOYMENT_LOGS:
    TTL.MINUTE,

  /**
   * Feature Flags
   */

  FEATURE_FLAGS:
    TTL.MINUTE * 10,

  /**
   * Metrics & Telemetry
   */

  METRICS:
    TTL.MINUTE,

  ANALYTICS:
    TTL.MINUTE * 15,

  /**
   * External APIs
   */

  GITHUB_API:
    TTL.MINUTE * 10,

  OPENAI_MODELS:
    TTL.HOUR * 12,

  /**
   * Static Data
   */

  CONFIG:
    TTL.HOUR,

  STATIC:
    TTL.DAY,
} as const;

/* =========================================================
 * TTL Helpers
 * ========================================================= */

export const minutes = (
  value: number
): number => {
  return (
    value * TTL.MINUTE
  );
};

export const hours = (
  value: number
): number => {
  return (
    value * TTL.HOUR
  );
};

export const days = (
  value: number
): number => {
  return (
    value * TTL.DAY
  );
};

export const weeks = (
  value: number
): number => {
  return (
    value * TTL.WEEK
  );
};

/* =========================================================
 * Dynamic TTL
 * ========================================================= */

export const calculateDynamicTtl =
  (
    options: {
      baseTtl: number;

      loadFactor?: number;

      priority?:
        | "LOW"
        | "MEDIUM"
        | "HIGH";

      volatility?:
        | "LOW"
        | "MEDIUM"
        | "HIGH";
    }
  ): number => {
    let ttl =
      options.baseTtl;

    /**
     * Load Factor
     */

    if (
      options.loadFactor
    ) {
      ttl =
        ttl *
        Math.max(
          0.5,
          Math.min(
            options.loadFactor,
            2
          )
        );
    }

    /**
     * Priority
     */

    switch (
      options.priority
    ) {
      case "HIGH":
        ttl *= 2;
        break;

      case "LOW":
        ttl *= 0.5;
        break;

      default:
        break;
    }

    /**
     * Volatility
     */

    switch (
      options.volatility
    ) {
      case "HIGH":
        ttl *= 0.5;
        break;

      case "LOW":
        ttl *= 2;
        break;

      default:
        break;
    }

    return Math.max(
      Math.floor(ttl),
      TTL.MINUTE
    );
  };

/* =========================================================
 * Sliding TTL
 * ========================================================= */

export const refreshTtl =
  async (
    key: string,
    ttlSeconds: number
  ): Promise<boolean> => {
    try {
      const value =
        await cacheGet(
          key
        );

      if (
        value === null
      ) {
        return false;
      }

      await cacheSet(
        key,
        value,
        ttlSeconds
      );

      return true;
    } catch (error) {
      logger.error({
        message:
          "Failed to refresh cache TTL",

        key,

        error,
      });

      return false;
    }
  };

/* =========================================================
 * Expiration Checks
 * ========================================================= */

export const isExpiringSoon =
  async (
    key: string,
    thresholdSeconds =
      TTL.MINUTE * 5
  ): Promise<boolean> => {
    try {
      const ttl =
        await cacheTtl(
          key
        );

      if (ttl < 0) {
        return true;
      }

      return (
        ttl <=
        thresholdSeconds
      );
    } catch (error) {
      logger.error({
        message:
          "Failed to check cache expiration",

        key,

        error,
      });

      return true;
    }
  };

/* =========================================================
 * TTL-aware Cache Wrapper
 * ========================================================= */

export const cacheWithTtlPolicy =
  async <
    T,
  >(
    key: string,
    value: T,
    policy: keyof typeof CACHE_TTL
  ): Promise<void> => {
    const ttl =
      CACHE_TTL[
        policy
      ];

    await cacheSet(
      key,
      value,
      ttl
    );
  };

/* =========================================================
 * Auto Refresh
 * ========================================================= */

export const autoRefreshCache =
  async <
    T,
  >(
    key: string,
    fetcher: () => Promise<T>,
    ttlSeconds: number,
    refreshThresholdSeconds =
      TTL.MINUTE * 5
  ): Promise<T> => {
    const cached =
      await cacheGet<T>(
        key
      );

    /**
     * Cache Hit
     */

    if (
      cached !== null
    ) {
      const expiringSoon =
        await isExpiringSoon(
          key,
          refreshThresholdSeconds
        );

      /**
       * Background Refresh
       */

      if (
        expiringSoon
      ) {
        void (async () => {
          try {
            const fresh =
              await fetcher();

            await cacheSet(
              key,
              fresh,
              ttlSeconds
            );

            logger.debug({
              message:
                "Background cache refresh completed",

              key,
            });
          } catch (error) {
            logger.error({
              message:
                "Background cache refresh failed",

              key,

              error,
            });
          }
        })();
      }

      return cached;
    }

    /**
     * Cache Miss
     */

    const fresh =
      await fetcher();

    await cacheSet(
      key,
      fresh,
      ttlSeconds
    );

    return fresh;
  };

/* =========================================================
 * Expiring Cache Cleaner
 * ========================================================= */

export const cleanupExpiredCache =
  async (
    keys: string[]
  ): Promise<number> => {
    let removed = 0;

    for (const key of keys) {
      const ttl =
        await cacheTtl(
          key
        );

      if (ttl <= 0) {
        await cacheDelete(
          key
        );

        removed++;
      }
    }

    logger.info({
      message:
        "Expired cache cleanup completed",

      removed,
    });

    return removed;
  };

/* =========================================================
 * TTL Formatter
 * ========================================================= */

export const formatTtl = (
  seconds: number
): string => {
  if (
    seconds <
    TTL.MINUTE
  ) {
    return `${seconds}s`;
  }

  if (
    seconds < TTL.HOUR
  ) {
    return `${Math.floor(
      seconds /
        TTL.MINUTE
    )}m`;
  }

  if (
    seconds < TTL.DAY
  ) {
    return `${Math.floor(
      seconds /
        TTL.HOUR
    )}h`;
  }

  return `${Math.floor(
    seconds /
      TTL.DAY
  )}d`;
};

/* =========================================================
 * Jittered TTL
 * ========================================================= */

export const withJitter = (
  ttlSeconds: number,
  percentage = 0.1
): number => {
  const jitter =
    ttlSeconds *
    percentage;

  const min =
    ttlSeconds -
    jitter;

  const max =
    ttlSeconds +
    jitter;

  return Math.floor(
    Math.random() *
      (max - min) +
      min
  );
};

/* =========================================================
 * Smart TTL Selection
 * ========================================================= */

export const selectSmartTtl =
  (
    category:
      | "STATIC"
      | "DYNAMIC"
      | "REALTIME"
      | "VOLATILE"
  ): number => {
    switch (
      category
    ) {
      case "STATIC":
        return TTL.DAY;

      case "DYNAMIC":
        return TTL.MINUTE *
          15;

      case "REALTIME":
        return TTL.MINUTE;

      case "VOLATILE":
        return TTL.SECOND *
          30;

      default:
        return TTL.HOUR;
    }
  };

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  TTL,

  CACHE_TTL,

  minutes,

  hours,

  days,

  weeks,

  calculateDynamicTtl,

  refreshTtl,

  isExpiringSoon,

  cacheWithTtlPolicy,

  autoRefreshCache,

  cleanupExpiredCache,

  formatTtl,

  withJitter,

  selectSmartTtl,
};