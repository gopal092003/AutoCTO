/* =========================================================
 * AutoCTO BullMQ Queue System
 * ========================================================= */

import {
  Queue,
  Worker,
  QueueEvents,
  Job,
  type JobsOptions,
  type Processor,
  type WorkerOptions,
  type QueueOptions,
} from "bullmq";

import Redis from "ioredis";

import PQueue from "p-queue";

import {
  logger,
} from "@autocto/logger";

import {
  trackApiRequest,
} from "@autocto/telemetry";

/* =========================================================
 * Environment
 * ========================================================= */

const REDIS_URL =
  process.env.REDIS_URL ??
  "redis://localhost:6379";

const QUEUE_PREFIX =
  process.env.QUEUE_PREFIX ??
  "autocto";

const DEFAULT_JOB_ATTEMPTS =
  Number(
    process.env
      .QUEUE_JOB_ATTEMPTS ??
      3
  );

const DEFAULT_JOB_BACKOFF_MS =
  Number(
    process.env
      .QUEUE_JOB_BACKOFF_MS ??
      5000
  );

const DEFAULT_CONCURRENCY =
  Number(
    process.env
      .QUEUE_CONCURRENCY ??
      5
  );

/* =========================================================
 * Redis Connection
 * ========================================================= */

export const redisConnection =
  new Redis(
    REDIS_URL,
    {
      maxRetriesPerRequest:
        null,

      enableReadyCheck:
        true,

      lazyConnect: true,
    }
  );

/* =========================================================
 * Queue Registry
 * ========================================================= */

const queueRegistry =
  new Map<
    string,
    Queue
  >();

const workerRegistry =
  new Map<
    string,
    Worker
  >();

const eventRegistry =
  new Map<
    string,
    QueueEvents
  >();

/* =========================================================
 * Types
 * ========================================================= */

export interface QueueJobData {
  jobId?: string;

  organizationId?: string;

  userId?: string;

  metadata?: Record<
    string,
    unknown
  >;
}

export interface CreateQueueOptions
  extends QueueOptions {
  defaultJobOptions?: JobsOptions;
}

export interface QueueStats {
  waiting: number;

  active: number;

  completed: number;

  failed: number;

  delayed: number;

  paused: number;
}

/* =========================================================
 * Queue Factory
 * ========================================================= */

export const createQueue =
  (
    name: string,
    options: CreateQueueOptions = {}
  ): Queue => {
    if (
      queueRegistry.has(
        name
      )
    ) {
      return queueRegistry.get(
        name
      ) as Queue;
    }

    const queue =
      new Queue(
        name,
        {
          connection:
            redisConnection,

          prefix:
            QUEUE_PREFIX,

          defaultJobOptions:
            {
              removeOnComplete:
                100,

              removeOnFail:
                1000,

              attempts:
                DEFAULT_JOB_ATTEMPTS,

              backoff: {
                type:
                  "exponential",

                delay:
                  DEFAULT_JOB_BACKOFF_MS,
              },

              ...options.defaultJobOptions,
            },

          ...options,
        }
      );

    queueRegistry.set(
      name,
      queue
    );

    logger.info({
      message:
        "Queue created",

      queue: name,
    });

    return queue;
  };

/* =========================================================
 * Queue Events
 * ========================================================= */

export const createQueueEvents =
  (
    name: string
  ): QueueEvents => {
    if (
      eventRegistry.has(
        name
      )
    ) {
      return eventRegistry.get(
        name
      ) as QueueEvents;
    }

    const events =
      new QueueEvents(
        name,
        {
          connection:
            redisConnection,

          prefix:
            QUEUE_PREFIX,
        }
      );

    events.on(
      "completed",
      ({
        jobId,
      }) => {
        logger.info({
          message:
            "Queue job completed",

          queue: name,

          jobId,
        });
      }
    );

    events.on(
      "failed",
      ({
        jobId,
        failedReason,
      }) => {
        logger.error({
          message:
            "Queue job failed",

          queue: name,

          jobId,

          failedReason,
        });
      }
    );

    eventRegistry.set(
      name,
      events
    );

    return events;
  };

/* =========================================================
 * Worker Factory
 * ========================================================= */

export const createWorker =
  <
    T extends QueueJobData,
  >(
    name: string,
    processor: Processor<T>,
    options: WorkerOptions = {}
  ): Worker<T> => {
    if (
      workerRegistry.has(
        name
      )
    ) {
      return workerRegistry.get(
        name
      ) as Worker<T>;
    }

    const worker =
      new Worker<T>(
        name,
        async (
          job
        ) => {
          const startedAt =
            performance.now();

          try {
            logger.info({
              message:
                "Processing queue job",

              queue: name,

              jobId:
                job.id,
            });

            const result =
              await processor(
                job
              );

            trackApiRequest(
              "QUEUE",
              name,
              200,
              performance.now() -
                startedAt
            );

            return result;
          } catch (error) {
            logger.error({
              message:
                "Queue worker processing failed",

              queue: name,

              jobId:
                job.id,

              error,
            });

            throw error;
          }
        },
        {
          connection:
            redisConnection,

          concurrency:
            DEFAULT_CONCURRENCY,

          prefix:
            QUEUE_PREFIX,

          ...options,
        }
      );

    worker.on(
      "completed",
      (
        job
      ) => {
        logger.info({
          message:
            "Worker job completed",

          queue: name,

          jobId:
            job?.id,
        });
      }
    );

    worker.on(
      "failed",
      (
        job,
        error
      ) => {
        logger.error({
          message:
            "Worker job failed",

          queue: name,

          jobId:
            job?.id,

          error,
        });
      }
    );

    workerRegistry.set(
      name,
      worker
    );

    return worker;
  };

/* =========================================================
 * Job Helpers
 * ========================================================= */

export const addJob =
  async <
    T extends QueueJobData,
  >(
    queueName: string,
    jobName: string,
    data: T,
    options?: JobsOptions
  ): Promise<Job<T>> => {
    const queue =
      createQueue(
        queueName
      );

    const job =
      await queue.add(
        jobName,
        data,
        options
      );

    logger.info({
      message:
        "Job added to queue",

      queue:
        queueName,

      jobName,

      jobId:
        job.id,
    });

    return job;
  };

export const addBulkJobs =
  async <
    T extends QueueJobData,
  >(
    queueName: string,
    jobs: Array<{
      name: string;

      data: T;

      opts?: JobsOptions;
    }>
  ): Promise<Job<T>[]> => {
    const queue =
      createQueue(
        queueName
      );

    return queue.addBulk(
      jobs
    );
  };

/* =========================================================
 * Delayed Jobs
 * ========================================================= */

export const addDelayedJob =
  async <
    T extends QueueJobData,
  >(
    queueName: string,
    jobName: string,
    data: T,
    delayMs: number,
    options?: JobsOptions
  ): Promise<Job<T>> => {
    return addJob(
      queueName,
      jobName,
      data,
      {
        delay: delayMs,

        ...options,
      }
    );
  };

/* =========================================================
 * Repeatable Jobs
 * ========================================================= */

export const addRepeatableJob =
  async <
    T extends QueueJobData,
  >(
    queueName: string,
    jobName: string,
    data: T,
    cron: string,
    options?: JobsOptions
  ): Promise<Job<T>> => {
    return addJob(
      queueName,
      jobName,
      data,
      {
        repeat: {
          pattern: cron,
        },

        ...options,
      }
    );
  };

/* =========================================================
 * Queue Stats
 * ========================================================= */

export const getQueueStats =
  async (
    queueName: string
  ): Promise<QueueStats> => {
    const queue =
      createQueue(
        queueName
      );

    const [
      waiting,
      active,
      completed,
      failed,
      delayed,
      paused,
    ] = await Promise.all([
      queue.getWaitingCount(),

      queue.getActiveCount(),

      queue.getCompletedCount(),

      queue.getFailedCount(),

      queue.getDelayedCount(),

      queue.isPaused(),
    ]);

    return {
      waiting,

      active,

      completed,

      failed,

      delayed,

      paused:
        paused ? 1 : 0,
    };
  };

/* =========================================================
 * Job Retrieval
 * ========================================================= */

export const getJob =
  async (
    queueName: string,
    jobId: string
  ): Promise<
    Job | undefined
  > => {
    const queue =
      createQueue(
        queueName
      );

    return queue.getJob(
      jobId
    );
  };

/* =========================================================
 * Queue Maintenance
 * ========================================================= */

export const cleanQueue =
  async (
    queueName: string
  ): Promise<void> => {
    const queue =
      createQueue(
        queueName
      );

    await Promise.all([
      queue.clean(
        0,
        1000,
        "completed"
      ),

      queue.clean(
        0,
        1000,
        "failed"
      ),
    ]);

    logger.info({
      message:
        "Queue cleaned",

      queue:
        queueName,
    });
  };

export const pauseQueue =
  async (
    queueName: string
  ): Promise<void> => {
    const queue =
      createQueue(
        queueName
      );

    await queue.pause();
  };

export const resumeQueue =
  async (
    queueName: string
  ): Promise<void> => {
    const queue =
      createQueue(
        queueName
      );

    await queue.resume();
  };

/* =========================================================
 * Local Task Queue
 * ========================================================= */

export const localTaskQueue =
  new PQueue({
    concurrency:
      DEFAULT_CONCURRENCY,
  });

/* =========================================================
 * Health Check
 * ========================================================= */

export const checkQueueHealth =
  async (): Promise<{
    healthy: boolean;

    latencyMs: number;
  }> => {
    const startedAt =
      performance.now();

    try {
      const pong =
        await redisConnection.ping();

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
 * Shutdown
 * ========================================================= */

export const shutdownQueues =
  async (): Promise<void> => {
    await Promise.all([
      ...Array.from(
        workerRegistry.values()
      ).map(
        async (
          worker
        ) =>
          worker.close()
      ),

      ...Array.from(
        queueRegistry.values()
      ).map(
        async (
          queue
        ) =>
          queue.close()
      ),

      ...Array.from(
        eventRegistry.values()
      ).map(
        async (
          events
        ) =>
          events.close()
      ),
    ]);

    await redisConnection.quit();

    logger.info({
      message:
        "All queues shut down successfully",
    });
  };

/* =========================================================
 * Graceful Shutdown
 * ========================================================= */

process.on(
  "SIGINT",
  async () => {
    await shutdownQueues();

    process.exit(0);
  }
);

process.on(
  "SIGTERM",
  async () => {
    await shutdownQueues();

    process.exit(0);
  }
);

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  createQueue,

  createQueueEvents,

  createWorker,

  addJob,

  addBulkJobs,

  addDelayedJob,

  addRepeatableJob,

  getQueueStats,

  getJob,

  cleanQueue,

  pauseQueue,

  resumeQueue,

  localTaskQueue,

  checkQueueHealth,

  shutdownQueues,
};