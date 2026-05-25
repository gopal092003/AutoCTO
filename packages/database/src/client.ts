/* =========================================================
 * AutoCTO Prisma Client
 * ========================================================= */

import {
  PrismaClient,
  Prisma,
} from "@prisma/client";

import {
  logger,
} from "@autocto/logger";

import {
  trackApiRequest,
} from "@autocto/telemetry";

/* =========================================================
 * Environment
 * ========================================================= */

const NODE_ENV =
  process.env.NODE_ENV ??
  "development";

const ENABLE_QUERY_LOGGING =
  process.env
    .ENABLE_QUERY_LOGGING ===
  "true";

/* =========================================================
 * Global Prisma
 * ========================================================= */

declare global {
  // eslint-disable-next-line no-var
  var __autocto_prisma__:
    | PrismaClient
    | undefined;
}

/* =========================================================
 * Prisma Client Factory
 * ========================================================= */

const createPrismaClient =
  (): PrismaClient => {
    const prisma =
      new PrismaClient({
        log:
          NODE_ENV ===
            "development" ||
          ENABLE_QUERY_LOGGING
            ? [
                {
                  emit: "event",

                  level: "query",
                },

                {
                  emit: "stdout",

                  level: "error",
                },

                {
                  emit: "stdout",

                  level: "warn",
                },
              ]
            : [
                {
                  emit: "stdout",

                  level: "error",
                },
              ],

        errorFormat:
          NODE_ENV ===
          "development"
            ? "pretty"
            : "minimal",
      });

    /* =====================================================
     * Query Logging
     * ===================================================== */

    if (
      NODE_ENV ===
        "development" ||
      ENABLE_QUERY_LOGGING
    ) {
      prisma.$on(
        "query",
        (
          event
        ) => {
          logger.debug({
            type: "DATABASE_QUERY",

            query:
              event.query,

            params:
              event.params,

            durationMs:
              event.duration,

            target:
              event.target,
          });

          trackApiRequest(
            "DATABASE",
            "query",
            200,
            event.duration
          );
        }
      );
    }

    /* =====================================================
     * Middleware
     * ===================================================== */

    prisma.$use(
      async (
        params,
        next
      ) => {
        const startedAt =
          performance.now();

        try {
          const result =
            await next(
              params
            );

          const durationMs =
            performance.now() -
            startedAt;

          logger.debug({
            type:
              "DATABASE_OPERATION",

            model:
              params.model,

            action:
              params.action,

            durationMs,
          });

          return result;
        } catch (error) {
          logger.error({
            type:
              "DATABASE_ERROR",

            model:
              params.model,

            action:
              params.action,

            error,
          });

          throw error;
        }
      }
    );

    return prisma;
  };

/* =========================================================
 * Prisma Singleton
 * ========================================================= */

export const prisma: PrismaClient =
  globalThis.__autocto_prisma__ ??
  createPrismaClient();

if (
  NODE_ENV !==
  "production"
) {
  globalThis.__autocto_prisma__ =
    prisma;
}

/* =========================================================
 * Connection Helpers
 * ========================================================= */

export const connectDatabase =
  async (): Promise<void> => {
    try {
      await prisma.$connect();

      logger.info({
        message:
          "Database connected successfully",
      });
    } catch (error) {
      logger.error({
        message:
          "Database connection failed",

        error,
      });

      throw error;
    }
  };

export const disconnectDatabase =
  async (): Promise<void> => {
    try {
      await prisma.$disconnect();

      logger.info({
        message:
          "Database disconnected successfully",
      });
    } catch (error) {
      logger.error({
        message:
          "Database disconnection failed",

        error,
      });

      throw error;
    }
  };

/* =========================================================
 * Health Check
 * ========================================================= */

export const checkDatabaseHealth =
  async (): Promise<{
    healthy: boolean;

    latencyMs: number;
  }> => {
    const startedAt =
      performance.now();

    try {
      await prisma.$queryRaw`
        SELECT 1
      `;

      return {
        healthy: true,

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
 * Transactions
 * ========================================================= */

export const runTransaction =
  async <T>(
    callback: (
      tx: Prisma.TransactionClient
    ) => Promise<T>
  ): Promise<T> => {
    return prisma.$transaction(
      async (
        transaction
      ) => {
        return callback(
          transaction
        );
      }
    );
  };

/* =========================================================
 * Pagination Helpers
 * ========================================================= */

export interface PaginationInput {
  page?: number;

  limit?: number;
}

export interface PaginationResult<T> {
  data: T[];

  pagination: {
    page: number;

    limit: number;

    total: number;

    totalPages: number;

    hasNextPage: boolean;

    hasPreviousPage: boolean;
  };
}

export const buildPagination =
  (
    input: PaginationInput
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
      skip:
        (page - 1) *
        limit,

      take: limit,

      page,

      limit,
    };
  };

export const createPaginationResult =
  <T>(
    data: T[],
    total: number,
    page: number,
    limit: number
  ): PaginationResult<T> => {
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
 * Prisma Error Helpers
 * ========================================================= */

export const isPrismaError =
  (
    error: unknown
  ): error is Prisma.PrismaClientKnownRequestError => {
    return (
      error instanceof
      Prisma.PrismaClientKnownRequestError
    );
  };

export const getPrismaErrorMessage =
  (
    error: unknown
  ): string => {
    if (
      error instanceof
      Prisma.PrismaClientKnownRequestError
    ) {
      switch (
        error.code
      ) {
        case "P2002":
          return "Unique constraint violation";

        case "P2025":
          return "Record not found";

        case "P2003":
          return "Foreign key constraint failed";

        case "P2014":
          return "Invalid relation";

        default:
          return error.message;
      }
    }

    if (
      error instanceof Error
    ) {
      return error.message;
    }

    return "Unknown database error";
  };

/* =========================================================
 * Graceful Shutdown
 * ========================================================= */

process.on(
  "beforeExit",
  async () => {
    await disconnectDatabase();
  }
);

/* =========================================================
 * Default Export
 * ========================================================= */

export default prisma;