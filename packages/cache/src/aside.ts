/* =========================================================
 * AutoCTO Cache-Aside Strategy
 * ========================================================= */

import {
  logger,
} from "@autocto/logger";

import {
  trackApiRequest,
} from "@autocto/telemetry";

import {
  cacheDelete,
  cacheGet,
  cacheSet,
} from "./redis";

/* =========================================================
 * Types
 * ========================================================= */

export interface CacheAsideOptions {
  ttlSeconds?: number;

  forceRefresh?: boolean;

  cacheNullValues?: boolean;

  staleWhileRevalidate?: boolean;

  staleTtlSeconds?: number;
}

export interface CacheAsideResult<
  T,
> {
  data: T;

  cacheHit: boolean;

  latencyMs: number;
}

export interface CacheInvalidationRule {
  pattern: string;

  tags?: string[];
}

/* =========================================================
 * Constants
 * ========================================================= */

const DEFAULT_TTL_SECONDS =
  Number(
    process.env
      .CACHE_DEFAULT_TTL ??
      3600
  );

const DEFAULT_STALE_TTL_SECONDS =
  Number(
    process.env
      .CACHE_STALE_TTL ??
      300
  );

/* =========================================================
 * Cache Aside
 * ========================================================= */

export const cacheAside =
  async <
    T,
  >(
    key: string,
    fetcher: () => Promise<T>,
    options: CacheAsideOptions = {}
  ): Promise<
    CacheAsideResult<T>
  > => {
    const startedAt =
      performance.now();

    const ttlSeconds =
      options.ttlSeconds ??
      DEFAULT_TTL_SECONDS;

    try {
      /**
       * Force Refresh
       */

      if (
        !options.forceRefresh
      ) {
        const cached =
          await cacheGet<T>(
            key
          );

        if (
          cached !== null
        ) {
          trackApiRequest(
            "CACHE",
            "HIT",
            200,
            performance.now() -
              startedAt
          );

          return {
            data: cached,

            cacheHit: true,

            latencyMs:
              performance.now() -
              startedAt,
          };
        }
      }

      /**
       * Fetch Fresh Data
       */

      const data =
        await fetcher();

      /**
       * Cache Result
       */

      if (
        data !== null ||
        options.cacheNullValues
      ) {
        await cacheSet(
          key,
          data,
          ttlSeconds
        );
      }

      trackApiRequest(
        "CACHE",
        "MISS",
        200,
        performance.now() -
          startedAt
      );

      return {
        data,

        cacheHit: false,

        latencyMs:
          performance.now() -
          startedAt,
      };
    } catch (error) {
      logger.error({
        message:
          "Cache-aside operation failed",

        key,

        error,
      });

      throw error;
    }
  };

/* =========================================================
 * Stale-While-Revalidate
 * ========================================================= */

export const staleWhileRevalidate =
  async <
    T,
  >(
    key: string,
    fetcher: () => Promise<T>,
    options: CacheAsideOptions = {}
  ): Promise<T> => {
    const staleKey =
      `${key}:stale`;

    const ttlSeconds =
      options.ttlSeconds ??
      DEFAULT_TTL_SECONDS;

    const staleTtlSeconds =
      options.staleTtlSeconds ??
      DEFAULT_STALE_TTL_SECONDS;

    try {
      /**
       * Try Fresh Cache
       */

      const fresh =
        await cacheGet<T>(
          key
        );

      if (
        fresh !== null
      ) {
        return fresh;
      }

      /**
       * Try Stale Cache
       */

      const stale =
        await cacheGet<T>(
          staleKey
        );

      if (
        stale !== null
      ) {
        /**
         * Background Refresh
         */

        void (async () => {
          try {
            const freshData =
              await fetcher();

            await cacheSet(
              key,
              freshData,
              ttlSeconds
            );

            await cacheSet(
              staleKey,
              freshData,
              staleTtlSeconds
            );
          } catch (error) {
            logger.error({
              message:
                "Background cache refresh failed",

              key,

              error,
            });
          }
        })();

        return stale;
      }

      /**
       * Fetch New Data
       */

      const data =
        await fetcher();

      await cacheSet(
        key,
        data,
        ttlSeconds
      );

      await cacheSet(
        staleKey,
        data,
        staleTtlSeconds
      );

      return data;
    } catch (error) {
      logger.error({
        message:
          "Stale-while-revalidate failed",

        key,

        error,
      });

      throw error;
    }
  };

/* =========================================================
 * Cache Invalidation
 * ========================================================= */

export const invalidateCache =
  async (
    keys: string[]
  ): Promise<void> => {
    await Promise.all(
      keys.map(
        async (key) => {
          await cacheDelete(
            key
          );

          logger.debug({
            message:
              "Cache invalidated",

            key,
          });
        }
      )
    );
  };

export const invalidateByPattern =
  async (
    patterns: string[]
  ): Promise<void> => {
    const {
      cacheDeletePattern,
    } = await import(
      "./redis"
    );

    await Promise.all(
      patterns.map(
        async (
          pattern
        ) => {
          const deleted =
            await cacheDeletePattern(
              pattern
            );

          logger.info({
            message:
              "Cache invalidation by pattern completed",

            pattern,

            deleted,
          });
        }
      )
    );
  };

/* =========================================================
 * Tagged Cache
 * ========================================================= */

const tagMap =
  new Map<
    string,
    Set<string>
  >();

export const registerCacheTags =
  (
    key: string,
    tags: string[]
  ): void => {
    for (const tag of tags) {
      if (
        !tagMap.has(
          tag
        )
      ) {
        tagMap.set(
          tag,
          new Set()
        );
      }

      tagMap
        .get(tag)
        ?.add(key);
    }
  };

export const invalidateTag =
  async (
    tag: string
  ): Promise<void> => {
    const keys =
      tagMap.get(tag);

    if (!keys) {
      return;
    }

    await invalidateCache(
      Array.from(keys)
    );

    tagMap.delete(tag);

    logger.info({
      message:
        "Cache tag invalidated",

      tag,
    });
  };

/* =========================================================
 * Memoization
 * ========================================================= */

export const memoize =
  <
    Args extends unknown[],
    Result,
  >(
    fn: (
      ...args: Args
    ) => Promise<Result>,
    options: {
      ttlSeconds?: number;

      keyPrefix?: string;
    } = {}
  ) => {
    return async (
      ...args: Args
    ): Promise<Result> => {
      const key =
        `${
          options.keyPrefix ??
          fn.name
        }:${JSON.stringify(
          args
        )}`;

      const result =
        await cacheAside<Result>(
          key,
          () => fn(...args),
          {
            ttlSeconds:
              options.ttlSeconds,
          }
        );

      return result.data;
    };
  };

/* =========================================================
 * Batch Cache
 * ========================================================= */

export const batchCacheAside =
  async <
    T,
  >(
    keys: string[],
    fetcher: (
      missingKeys: string[]
    ) => Promise<
      Record<
        string,
        T
      >
    >,
    ttlSeconds =
      DEFAULT_TTL_SECONDS
  ): Promise<
    Record<
      string,
      T
    >
  > => {
    const result: Record<
      string,
      T
    > = {};

    const missing: string[] =
      [];

    /**
     * Resolve Cached Values
     */

    await Promise.all(
      keys.map(
        async (key) => {
          const cached =
            await cacheGet<T>(
              key
            );

          if (
            cached !== null
          ) {
            result[key] =
              cached;
          } else {
            missing.push(
              key
            );
          }
        }
      )
    );

    /**
     * Fetch Missing
     */

    if (
      missing.length > 0
    ) {
      const fetched =
        await fetcher(
          missing
        );

      await Promise.all(
        Object.entries(
          fetched
        ).map(
          async ([
            key,
            value,
          ]) => {
            result[key] =
              value;

            await cacheSet(
              key,
              value,
              ttlSeconds
            );
          }
        )
      );
    }

    return result;
  };

/* =========================================================
 * Warmup Helpers
 * ========================================================= */

export const warmupCache =
  async <
    T,
  >(
    entries: Array<{
      key: string;

      fetcher: () => Promise<T>;

      ttlSeconds?: number;
    }>
  ): Promise<void> => {
    await Promise.all(
      entries.map(
        async (
          entry
        ) => {
          try {
            const value =
              await entry.fetcher();

            await cacheSet(
              entry.key,
              value,
              entry.ttlSeconds
            );

            logger.info({
              message:
                "Cache warmed",

              key:
                entry.key,
            });
          } catch (error) {
            logger.error({
              message:
                "Cache warmup failed",

              key:
                entry.key,

              error,
            });
          }
        }
      )
    );
  };

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  cacheAside,

  staleWhileRevalidate,

  invalidateCache,

  invalidateByPattern,

  registerCacheTags,

  invalidateTag,

  memoize,

  batchCacheAside,

  warmupCache,
};