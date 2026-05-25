/* =========================================================
 * AutoCTO Structured Logger
 * ========================================================= */

import pino, {
  type Logger,
  type LoggerOptions,
} from "pino";

import {
  randomUUID,
} from "node:crypto";

/* =========================================================
 * Environment
 * ========================================================= */

const NODE_ENV =
  process.env.NODE_ENV ??
  "development";

const LOG_LEVEL =
  process.env.LOG_LEVEL ??
  "info";

const ENABLE_JSON_LOGS =
  process.env.ENABLE_JSON_LOGS ===
  "true";

/* =========================================================
 * Types
 * ========================================================= */

export interface LogContext {
  requestId?: string;

  organizationId?: string;

  projectId?: string;

  workflowId?: string;

  agentId?: string;

  deploymentId?: string;

  userId?: string;

  service?: string;

  [key: string]:
    | unknown
    | undefined;
}

export interface LogEvent {
  event: string;

  message: string;

  context?: LogContext;

  metadata?: Record<
    string,
    unknown
  >;
}

export interface PerformanceLog {
  operation: string;

  durationMs: number;

  success: boolean;

  context?: LogContext;

  metadata?: Record<
    string,
    unknown
  >;
}

/* =========================================================
 * Base Logger Config
 * ========================================================= */

const loggerOptions: LoggerOptions =
  {
    level: LOG_LEVEL,

    timestamp:
      pino.stdTimeFunctions.isoTime,

    base: {
      service: "autocto",

      environment:
        NODE_ENV,

      pid: process.pid,
    },

    formatters: {
      level(label) {
        return {
          level:
            label.toUpperCase(),
        };
      },
    },

    redact: {
      paths: [
        "password",
        "token",
        "accessToken",
        "refreshToken",
        "authorization",
        "cookie",
        "secret",
        "apiKey",
        "privateKey",
      ],

      censor:
        "[REDACTED]",
    },
  };

/* =========================================================
 * Pretty Logging (Development)
 * ========================================================= */

if (
  NODE_ENV !==
    "production" &&
  !ENABLE_JSON_LOGS
) {
  loggerOptions.transport = {
    target:
      "pino-pretty",

    options: {
      colorize: true,

      translateTime:
        "SYS:standard",

      ignore:
        "pid,hostname",

      singleLine: false,
    },
  };
}

/* =========================================================
 * Root Logger
 * ========================================================= */

export const logger: Logger =
  pino(loggerOptions);

/* =========================================================
 * Child Logger Factory
 * ========================================================= */

export const createLogger = (
  context?: LogContext
): Logger => {
  return logger.child({
    ...context,
  });
};

/* =========================================================
 * Request Logger
 * ========================================================= */

export const createRequestLogger =
  (
    context?: LogContext
  ): Logger => {
    return createLogger({
      requestId:
        context?.requestId ??
        randomUUID(),

      ...context,
    });
  };

/* =========================================================
 * Event Logging
 * ========================================================= */

export const logEvent = (
  event: LogEvent
): void => {
  logger.info({
    type: "EVENT",

    event: event.event,

    message:
      event.message,

    context:
      event.context,

    metadata:
      event.metadata,
  });
};

/* =========================================================
 * Error Logging
 * ========================================================= */

export const logError = (
  error: unknown,
  context?: LogContext,
  metadata?: Record<
    string,
    unknown
  >
): void => {
  if (
    error instanceof Error
  ) {
    logger.error({
      type: "ERROR",

      message:
        error.message,

      stack:
        error.stack,

      name: error.name,

      context,

      metadata,
    });

    return;
  }

  logger.error({
    type: "ERROR",

    error,

    context,

    metadata,
  });
};

/* =========================================================
 * Performance Logging
 * ========================================================= */

export const logPerformance =
  (
    event: PerformanceLog
  ): void => {
    logger.info({
      type: "PERFORMANCE",

      operation:
        event.operation,

      durationMs:
        event.durationMs,

      success:
        event.success,

      context:
        event.context,

      metadata:
        event.metadata,
    });
  };

/* =========================================================
 * Audit Logging
 * ========================================================= */

export const logAudit = (
  action: string,
  context?: LogContext,
  metadata?: Record<
    string,
    unknown
  >
): void => {
  logger.info({
    type: "AUDIT",

    action,

    context,

    metadata,
  });
};

/* =========================================================
 * Security Logging
 * ========================================================= */

export const logSecurityEvent =
  (
    event: string,
    severity:
      | "LOW"
      | "MEDIUM"
      | "HIGH"
      | "CRITICAL",
    context?: LogContext,
    metadata?: Record<
      string,
      unknown
    >
  ): void => {
    logger.warn({
      type: "SECURITY",

      severity,

      event,

      context,

      metadata,
    });
  };

/* =========================================================
 * Workflow Logging
 * ========================================================= */

export const logWorkflowEvent =
  (
    workflowId: string,
    event: string,
    context?: LogContext,
    metadata?: Record<
      string,
      unknown
    >
  ): void => {
    logger.info({
      type: "WORKFLOW",

      workflowId,

      event,

      context,

      metadata,
    });
  };

/* =========================================================
 * Agent Logging
 * ========================================================= */

export const logAgentEvent =
  (
    agentId: string,
    event: string,
    context?: LogContext,
    metadata?: Record<
      string,
      unknown
    >
  ): void => {
    logger.info({
      type: "AGENT",

      agentId,

      event,

      context,

      metadata,
    });
  };

/* =========================================================
 * Deployment Logging
 * ========================================================= */

export const logDeploymentEvent =
  (
    deploymentId: string,
    event: string,
    context?: LogContext,
    metadata?: Record<
      string,
      unknown
    >
  ): void => {
    logger.info({
      type:
        "DEPLOYMENT",

      deploymentId,

      event,

      context,

      metadata,
    });
  };

/* =========================================================
 * Timer Helper
 * ========================================================= */

export const createTimer = (
  operation: string,
  context?: LogContext
): {
  end: (
    success?: boolean,
    metadata?: Record<
      string,
      unknown
    >
  ) => void;
} => {
  const startedAt =
    performance.now();

  return {
    end: (
      success = true,
      metadata
    ) => {
      const durationMs =
        performance.now() -
        startedAt;

      logPerformance({
        operation,

        durationMs,

        success,

        context,

        metadata,
      });
    },
  };
};

/* =========================================================
 * Async Wrapper
 * ========================================================= */

export const withLogging =
  async <T>(
    operation: string,
    fn: () => Promise<T>,
    context?: LogContext
  ): Promise<T> => {
    const timer =
      createTimer(
        operation,
        context
      );

    try {
      logger.info({
        type: "START",

        operation,

        context,
      });

      const result =
        await fn();

      timer.end(true);

      logger.info({
        type: "SUCCESS",

        operation,

        context,
      });

      return result;
    } catch (error) {
      timer.end(false);

      logError(
        error,
        context,
        {
          operation,
        }
      );

      throw error;
    }
  };

/* =========================================================
 * Stream Helper
 * ========================================================= */

export const flushLogs =
  async (): Promise<void> => {
    return new Promise(
      (
        resolve,
        reject
      ) => {
        logger.flush(
          (
            error?: Error
          ) => {
            if (error) {
              reject(
                error
              );

              return;
            }

            resolve();
          }
        );
      }
    );
  };

/* =========================================================
 * Default Export
 * ========================================================= */

export default logger;