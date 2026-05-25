/* =========================================================
 * AutoCTO Database Helpers
 * ========================================================= */

import type {
  Prisma,
} from "@prisma/client";

import {
  logger,
} from "@autocto/logger";

/* =========================================================
 * Types
 * ========================================================= */

export interface PaginationInput {
  page?: number;

  limit?: number;
}

export interface PaginationMeta {
  page: number;

  limit: number;

  total: number;

  totalPages: number;

  hasNextPage: boolean;

  hasPreviousPage: boolean;
}

export interface PaginatedResult<T> {
  data: T[];

  pagination: PaginationMeta;
}

export interface CursorPaginationInput {
  cursor?: string;

  limit?: number;
}

export interface CursorPaginationResult<T> {
  data: T[];

  nextCursor?: string;

  hasMore: boolean;
}

export interface SoftDeleteFields {
  deletedAt?: Date | null;

  updatedAt?: Date;
}

/* =========================================================
 * Pagination Helpers
 * ========================================================= */

export const normalizePagination =
  (
    input: PaginationInput = {}
  ) => {
    const page = Math.max(
      input.page ?? 1,
      1
    );

    const limit = Math.min(
      Math.max(
        input.limit ?? 20,
        1
      ),
      100
    );

    return {
      page,

      limit,

      skip:
        (page - 1) *
        limit,

      take: limit,
    };
  };

export const buildPaginatedResult =
  <T>(
    data: T[],
    total: number,
    page: number,
    limit: number
  ): PaginatedResult<T> => {
    const totalPages =
      Math.ceil(
        total / limit
      );

    return {
      data,

      pagination: {
        page,

        limit,

        total,

        totalPages,

        hasNextPage:
          page <
          totalPages,

        hasPreviousPage:
          page > 1,
      },
    };
  };

/* =========================================================
 * Cursor Pagination
 * ========================================================= */

export const normalizeCursorPagination =
  (
    input: CursorPaginationInput = {}
  ) => {
    const limit = Math.min(
      Math.max(
        input.limit ?? 20,
        1
      ),
      100
    );

    return {
      cursor:
        input.cursor,

      take: limit + 1,
    };
  };

export const buildCursorPaginationResult =
  <
    T extends {
      id: string;
    },
  >(
    data: T[],
    limit: number
  ): CursorPaginationResult<T> => {
    const hasMore =
      data.length > limit;

    const items = hasMore
      ? data.slice(
          0,
          limit
        )
      : data;

    return {
      data: items,

      nextCursor:
        hasMore
          ? items.at(-1)?.id
          : undefined,

      hasMore,
    };
  };

/* =========================================================
 * Search Helpers
 * ========================================================= */

export const buildSearchQuery =
  (
    query?: string,
    fields: string[] = []
  ):
    | Prisma.JsonObject
    | undefined => {
    if (
      !query ||
      fields.length === 0
    ) {
      return undefined;
    }

    return {
      OR: fields.map(
        (field) => ({
          [field]: {
            contains:
              query,

            mode:
              "insensitive",
          },
        })
      ),
    };
  };

/* =========================================================
 * Sorting Helpers
 * ========================================================= */

export const buildSortQuery =
  (
    sortBy = "createdAt",
    sortOrder:
      | "asc"
      | "desc" = "desc"
  ): Record<
    string,
    Prisma.SortOrder
  > => {
    return {
      [sortBy]:
        sortOrder,
    };
  };

/* =========================================================
 * Soft Delete Helpers
 * ========================================================= */

export const buildSoftDeleteUpdate =
  (): SoftDeleteFields => {
    return {
      deletedAt:
        new Date(),

      updatedAt:
        new Date(),
    };
  };

export const buildNotDeletedQuery =
  (): Prisma.JsonObject => {
    return {
      deletedAt: null,
    };
  };

/* =========================================================
 * Date Range Helpers
 * ========================================================= */

export const buildDateRangeQuery =
  (
    from?: Date,
    to?: Date
  ):
    | Prisma.DateTimeFilter
    | undefined => {
    if (
      !from &&
      !to
    ) {
      return undefined;
    }

    return {
      ...(from && {
        gte: from,
      }),

      ...(to && {
        lte: to,
      }),
    };
  };

/* =========================================================
 * Transaction Retry
 * ========================================================= */

export const withTransactionRetry =
  async <T>(
    operation: () => Promise<T>,
    retries = 3,
    delayMs = 300
  ): Promise<T> => {
    let lastError: unknown;

    for (
      let attempt = 1;
      attempt <= retries;
      attempt++
    ) {
      try {
        return await operation();
      } catch (error) {
        lastError = error;

        logger.warn({
          message:
            "Transaction retry attempt failed",

          attempt,

          retries,

          error,
        });

        if (
          attempt <
          retries
        ) {
          await new Promise(
            (
              resolve
            ) => {
              setTimeout(
                resolve,
                delayMs *
                  attempt
              );
            }
          );
        }
      }
    }

    throw lastError;
  };

/* =========================================================
 * Prisma Select Helpers
 * ========================================================= */

export const timestampsSelect =
  {
    createdAt: true,

    updatedAt: true,
  } as const;

export const userPublicSelect =
  {
    id: true,

    email: true,

    username: true,

    fullName: true,

    avatarUrl: true,

    role: true,

    status: true,

    organizationId: true,

    createdAt: true,

    updatedAt: true,
  } as const;

export const projectPublicSelect =
  {
    id: true,

    name: true,

    slug: true,

    description: true,

    repositoryUrl: true,

    branch: true,

    status: true,

    createdAt: true,

    updatedAt: true,
  } as const;

/* =========================================================
 * ID Validation
 * ========================================================= */

export const isValidCuid = (
  value: string
): boolean => {
  return /^c[a-z0-9]{24}$/i.test(
    value
  );
};

export const assertValidId = (
  value: string,
  field = "id"
): void => {
  if (
    !isValidCuid(
      value
    )
  ) {
    throw new Error(
      `Invalid ${field}`
    );
  }
};

/* =========================================================
 * Query Timing
 * ========================================================= */

export const measureQuery =
  async <T>(
    operationName: string,
    query: () => Promise<T>
  ): Promise<T> => {
    const startedAt =
      performance.now();

    try {
      const result =
        await query();

      logger.debug({
        type:
          "DATABASE_QUERY_METRIC",

        operation:
          operationName,

        durationMs:
          performance.now() -
          startedAt,
      });

      return result;
    } catch (error) {
      logger.error({
        type:
          "DATABASE_QUERY_ERROR",

        operation:
          operationName,

        durationMs:
          performance.now() -
          startedAt,

        error,
      });

      throw error;
    }
  };

/* =========================================================
 * Batch Helpers
 * ========================================================= */

export const chunkArray = <
  T,
>(
  array: T[],
  size: number
): T[][] => {
  const chunks: T[][] =
    [];

  for (
    let index = 0;
    index <
    array.length;
    index += size
  ) {
    chunks.push(
      array.slice(
        index,
        index + size
      )
    );
  }

  return chunks;
};

/* =========================================================
 * JSON Helpers
 * ========================================================= */

export const safeJsonParse = <
  T,
>(
  value: string,
  fallback: T
): T => {
  try {
    return JSON.parse(
      value
    ) as T;
  } catch {
    return fallback;
  }
};

export const safeJsonStringify =
  (
    value: unknown
  ): string => {
    try {
      return JSON.stringify(
        value
      );
    } catch {
      return "{}";
    }
  };

/* =========================================================
 * Prisma Include Helpers
 * ========================================================= */

export const projectRelationsInclude =
  {
    owner: {
      select:
        userPublicSelect,
    },

    workflows: true,

    deployments:
      true,
  } as const;

export const workflowRelationsInclude =
  {
    project: {
      select:
        projectPublicSelect,
    },

    agents: true,

    executions:
      true,
  } as const;

/* =========================================================
 * Environment Helpers
 * ========================================================= */

export const isProduction =
  (): boolean => {
    return (
      process.env
        .NODE_ENV ===
      "production"
    );
  };

export const isDevelopment =
  (): boolean => {
    return (
      process.env
        .NODE_ENV ===
      "development"
    );
  };

export const isTest =
  (): boolean => {
    return (
      process.env
        .NODE_ENV ===
      "test"
    );
  };

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  normalizePagination,

  buildPaginatedResult,

  normalizeCursorPagination,

  buildCursorPaginationResult,

  buildSearchQuery,

  buildSortQuery,

  buildSoftDeleteUpdate,

  buildNotDeletedQuery,

  buildDateRangeQuery,

  withTransactionRetry,

  timestampsSelect,

  userPublicSelect,

  projectPublicSelect,

  isValidCuid,

  assertValidId,

  measureQuery,

  chunkArray,

  safeJsonParse,

  safeJsonStringify,

  projectRelationsInclude,

  workflowRelationsInclude,
};