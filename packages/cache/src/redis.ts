/* =========================================================
 * AutoCTO Redis Cache Layer
 * ========================================================= */

import Redis from "ioredis";

import {
  logger,
} from "@autocto/logger";

import {
  trackApiRequest,
} from "@autocto/telemetry";

import {
  LRUCache,
} from "lru-cache";

/* =========================================================
 * Environment
 * ========================================================= */

const REDIS_URL =
  process.env.REDIS_URL ??
  "redis://localhost:6379";

const CACHE_PREFIX =
  process.env.CACHE_PREFIX ??
  "autocto";

const DEFAULT_TTL_SECONDS =
  Number(
    process.env
      .CACHE_DEFAULT_TTL ??
      3600
  );

const ENABLE_MEMORY_CACHE =
  process.env
    .ENABLE_MEMORY_CACHE !==
  "false";

const MEMORY_CACHE_MAX =
  Number(
    process.env
      .MEMORY_CACHE_MAX ??
      1000
  );

/* =========================================================
 * Redis Client
 * ========================================================= */

export const redis =
  new Redis(
    REDIS_URL,
    {
      lazyConnect: true,

      maxRetriesPerRequest:
        5,

      enableReadyCheck:
        true,

      retryStrategy: (
        attempts
      ) => {
        return Math.min(
          attempts * 200,
          3000
        );
      },
    }
  );

/* =========================================================
 * Memory Cache
 * ========================================================= */

export const memoryCache =
  ENABLE_MEMORY_CACHE
    ? new LRUCache<
        string,
        unknown
      >({
        max: MEMORY_CACHE_MAX,

        ttl:
          DEFAULT_TTL_SECONDS *
          1000,

        allowStale: false,
      })
    : null;

/* =========================================================
 * Event Handlers
 * ========================================================= */

redis.on(
  "connect",
  () => {
    logger.info({
      message:
        "Redis cache connected",
    });
  }
);

redis.on(
  "error",
  (
    error
  ) => {
    logger.error({
      message:
        "Redis cache error",

      error,
    });
  }
);

redis.on(
  "reconnecting",
  () => {
    logger.warn({
      message:
        "Redis reconnecting",
    });
  }
);

/* =========================================================
 * Helpers
 * ========================================================= */

export const buildCacheKey =
  (
    ...parts: Array<
      string | number
    >
  ): string => {
    return [
      CACHE_PREFIX,
      ...parts,
    ].join(":");
  };

export const serialize =
  (
    value: unknown
  ): string => {
    return JSON.stringify(
      value
    );
  };

export const deserialize =
  <T>(
    value: string
  ): T => {
    return JSON.parse(
      value
    ) as T;
  };

/* =========================================================
 * Cache Get
 * ========================================================= */

export const cacheGet =
  async <
    T,
  >(
    key: string
  ): Promise<T | null> => {
    const startedAt =
      performance.now();

    try {
      /**
       * Memory Cache First
       */

      if (
        memoryCache?.has(
          key
        )
      ) {
        return memoryCache.get(
          key
        ) as T;
      }

      /**
       * Redis Cache
       */

      const value =
        await redis.get(
          key
        );

      trackApiRequest(
        "CACHE",
        "GET",
        200,
        performance.now() -
          startedAt
      );

      if (!value) {
        return null;
      }

      const parsed =
        deserialize<T>(
          value
        );

      /**
       * Backfill Memory Cache
       */

      memoryCache?.set(
        key,
        parsed
      );

      return parsed;
    } catch (error) {
      logger.error({
        message:
          "Cache GET failed",

        key,

        error,
      });

      return null;
    }
  };

/* =========================================================
 * Cache Set
 * ========================================================= */

export const cacheSet =
  async (
    key: string,
    value: unknown,
    ttlSeconds =
      DEFAULT_TTL_SECONDS
  ): Promise<void> => {
    const startedAt =
      performance.now();

    try {
      const serialized =
        serialize(
          value
        );

      await redis.set(
        key,
        serialized,
        "EX",
        ttlSeconds
      );

      memoryCache?.set(
        key,
        value,
        {
          ttl:
            ttlSeconds *
            1000,
        }
      );

      trackApiRequest(
        "CACHE",
        "SET",
        200,
        performance.now() -
          startedAt
      );
    } catch (error) {
      logger.error({
        message:
          "Cache SET failed",

        key,

        error,
      });
    }
  };

/* =========================================================
 * Cache Delete
 * ========================================================= */

export const cacheDelete =
  async (
    key: string
  ): Promise<void> => {
    try {
      await redis.del(
        key
      );

      memoryCache?.delete(
        key
      );
    } catch (error) {
      logger.error({
        message:
          "Cache DELETE failed",

        key,

        error,
      });
    }
  };

/* =========================================================
 * Cache Exists
 * ========================================================= */

export const cacheExists =
  async (
    key: string
  ): Promise<boolean> => {
    try {
      if (
        memoryCache?.has(
          key
        )
      ) {
        return true;
      }

      const exists =
        await redis.exists(
          key
        );

      return exists === 1;
    } catch (error) {
      logger.error({
        message:
          "Cache EXISTS failed",

        key,

        error,
      });

      return false;
    }
  };

/* =========================================================
 * Cache TTL
 * ========================================================= */

export const cacheTtl =
  async (
    key: string
  ): Promise<number> => {
    try {
      return await redis.ttl(
        key
      );
    } catch (error) {
      logger.error({
        message:
          "Cache TTL failed",

        key,

        error,
      });

      return -1;
    }
  };

/* =========================================================
 * Increment / Decrement
 * ========================================================= */

export const cacheIncrement =
  async (
    key: string,
    amount = 1
  ): Promise<number> => {
    return redis.incrby(
      key,
      amount
    );
  };

export const cacheDecrement =
  async (
    key: string,
    amount = 1
  ): Promise<number> => {
    return redis.decrby(
      key,
      amount
    );
  };

/* =========================================================
 * Pattern Delete
 * ========================================================= */

export const cacheDeletePattern =
  async (
    pattern: string
  ): Promise<number> => {
    const keys =
      await redis.keys(
        buildCacheKey(
          pattern
        )
      );

    if (
      keys.length === 0
    ) {
      return 0;
    }

    await redis.del(
      ...keys
    );

    /**
     * Memory Cache Cleanup
     */

    if (
      memoryCache
    ) {
      for (const key of keys) {
        memoryCache.delete(
          key
        );
      }
    }

    return keys.length;
  };

/* =========================================================
 * JSON Helpers
 * ========================================================= */

export const cacheJsonSet =
  async <
    T,
  >(
    key: string,
    value: T,
    ttlSeconds?: number
  ): Promise<void> => {
    await cacheSet(
      key,
      value,
      ttlSeconds
    );
  };

export const cacheJsonGet =
  async <
    T,
  >(
    key: string
  ): Promise<T | null> => {
    return cacheGet<T>(
      key
    );
  };

/* =========================================================
 * Cache Wrapper
 * ========================================================= */

export const withCache =
  async <
    T,
  >(
    key: string,
    handler: () => Promise<T>,
    ttlSeconds =
      DEFAULT_TTL_SECONDS
  ): Promise<T> => {
    const cached =
      await cacheGet<T>(
        key
      );

    if (
      cached !== null
    ) {
      return cached;
    }

    const result =
      await handler();

    await cacheSet(
      key,
      result,
      ttlSeconds
    );

    return result;
  };

/* =========================================================
 * Rate Limiting
 * ========================================================= */

export const rateLimit =
  async (
    key: string,
    limit: number,
    windowSeconds: number
  ): Promise<{
    allowed: boolean;

    remaining: number;

    resetIn: number;
  }> => {
    const cacheKey =
      buildCacheKey(
        "ratelimit",
        key
      );

    const current =
      await redis.incr(
        cacheKey
      );

    if (current === 1) {
      await redis.expire(
        cacheKey,
        windowSeconds
      );
    }

    const ttl =
      await redis.ttl(
        cacheKey
      );

    return {
      allowed:
        current <= limit,

      remaining:
        Math.max(
          limit -
            current,
          0
        ),

      resetIn: ttl,
    };
  };

/* =========================================================
 * Distributed Lock
 * ========================================================= */

export const acquireLock =
  async (
    key: string,
    ttlMs = 30000
  ): Promise<boolean> => {
    const result =
      await redis.set(
        buildCacheKey(
          "lock",
          key
        ),
        crypto.randomUUID(),
        "PX",
        ttlMs,
        "NX"
      );

    return result === "OK";
  };

export const releaseLock =
  async (
    key: string
  ): Promise<void> => {
    await redis.del(
      buildCacheKey(
        "lock",
        key
      )
    );
  };

/* =========================================================
 * Queue Helpers
 * ========================================================= */

export const enqueue =
  async (
    queue: string,
    payload: unknown
  ): Promise<void> => {
    await redis.lpush(
      buildCacheKey(
        "queue",
        queue
      ),
      serialize(
        payload
      )
    );
  };

export const dequeue =
  async <
    T,
  >(
    queue: string
  ): Promise<T | null> => {
    const result =
      await redis.rpop(
        buildCacheKey(
          "queue",
          queue
        )
      );

    if (!result) {
      return null;
    }

    return deserialize<T>(
      result
    );
  };

/* =========================================================
 * Cache Flush
 * ========================================================= */

export const flushCache =
  async (): Promise<void> => {
    await redis.flushdb();

    memoryCache?.clear();

    logger.warn({
      message:
        "Entire cache flushed",
    });
  };

/* =========================================================
 * Cache Health
 * ========================================================= */

export const checkCacheHealth =
  async (): Promise<{
    healthy: boolean;

    latencyMs: number;
  }> => {
    const startedAt =
      performance.now();

    try {
      const pong =
        await redis.ping();

      return {
        healthy:
          pong === "PONG",

        latencyMs:
          performance.now() -
          startedAt,
      };
    } catch {
      return {
        healthy: false,

        latencyMs:
          performance.now() -
          startedAt,
      };
    }
  };

/* =========================================================
 * Graceful Shutdown
 * ========================================================= */

export const disconnectCache =
  async (): Promise<void> => {
    await redis.quit();

    logger.info({
      message:
        "Redis cache disconnected",
    });
  };

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  redis,

  memoryCache,

  buildCacheKey,

  cacheGet,

  cacheSet,

  cacheDelete,

  cacheExists,

  cacheTtl,

  cacheIncrement,

  cacheDecrement,

  cacheDeletePattern,

  cacheJsonGet,

  cacheJsonSet,

  withCache,

  rateLimit,

  acquireLock,

  releaseLock,

  enqueue,

  dequeue,

  flushCache,

  checkCacheHealth,

  disconnectCache,
};