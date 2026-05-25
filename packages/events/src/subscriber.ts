/* =========================================================
 * AutoCTO Event Subscriber
 * ========================================================= */

import EventEmitter from "eventemitter3";

import {
  logger,
} from "@autocto/logger";

import {
  trackApiRequest,
} from "@autocto/telemetry";

import {
  addJob,
} from "@autocto/queue/src/bullmq";

import {
  cacheGet,
  cacheSet,
} from "@autocto/cache/src/redis";

import {
  eventBus,
} from "./publisher";

import {
  genericEventSchema,
  type GenericEvent,
  type EventType,
} from "./schemas";

/* =========================================================
 * Constants
 * ========================================================= */

const DEDUPE_TTL_SECONDS =
  Number(
    process.env
      .EVENT_DEDUPE_TTL ??
      300
  );

const MAX_HANDLER_TIMEOUT_MS =
  Number(
    process.env
      .EVENT_HANDLER_TIMEOUT ??
      30000
  );

const ENABLE_DEDUPLICATION =
  process.env
    .EVENT_DEDUPLICATION !==
  "false";

/* =========================================================
 * Types
 * ========================================================= */

export interface EventHandlerOptions {
  async?: boolean;

  retries?: number;

  queueName?: string;

  timeoutMs?: number;

  dedupe?: boolean;
}

export interface EventSubscription {
  id: string;

  eventType:
    | EventType
    | "*";

  createdAt: Date;

  active: boolean;
}

export type EventHandler =
  (
    event: GenericEvent
  ) =>
    | Promise<void>
    | void;

/* =========================================================
 * Internal Registry
 * ========================================================= */

const subscriptionRegistry =
  new Map<
    string,
    {
      eventType:
        | EventType
        | "*";

      handler: EventHandler;

      options: EventHandlerOptions;
    }
  >();

/* =========================================================
 * Helpers
 * ========================================================= */

const buildDedupeKey =
  (
    eventId: string
  ): string => {
    return `event:dedupe:${eventId}`;
  };

const withTimeout =
  async (
    promise: Promise<void>,
    timeoutMs: number
  ): Promise<void> => {
    return Promise.race([
      promise,

      new Promise<void>(
        (
          _resolve,
          reject
        ) => {
          setTimeout(
            () => {
              reject(
                new Error(
                  `Event handler timed out after ${timeoutMs}ms`
                )
              );
            },
            timeoutMs
          );
        }
      ),
    ]);
  };

const shouldSkipDuplicate =
  async (
    eventId: string
  ): Promise<boolean> => {
    if (
      !ENABLE_DEDUPLICATION
    ) {
      return false;
    }

    const key =
      buildDedupeKey(
        eventId
      );

    const exists =
      await cacheGet(
        key
      );

    if (exists) {
      return true;
    }

    await cacheSet(
      key,
      true,
      DEDUPE_TTL_SECONDS
    );

    return false;
  };

/* =========================================================
 * Subscribe
 * ========================================================= */

export const subscribe =
  (
    eventType:
      | EventType
      | "*",
    handler: EventHandler,
    options: EventHandlerOptions = {}
  ): EventSubscription => {
    const subscriptionId =
      crypto.randomUUID();

    const wrappedHandler =
      async (
        event: GenericEvent
      ) => {
        const startedAt =
          performance.now();

        try {
          /**
           * Validate
           */

          const validatedEvent =
            genericEventSchema.parse(
              event
            );

          /**
           * Deduplication
           */

          if (
            options.dedupe !==
              false &&
            validatedEvent.id
          ) {
            const duplicate =
              await shouldSkipDuplicate(
                validatedEvent.id
              );

            if (
              duplicate
            ) {
              logger.warn({
                message:
                  "Duplicate event skipped",

                eventId:
                  validatedEvent.id,

                eventType:
                  validatedEvent.type,
              });

              return;
            }
          }

          /**
           * Async Queue Processing
           */

          if (
            options.async &&
            options.queueName
          ) {
            await addJob(
              options.queueName,
              validatedEvent.type,
              {
                event:
                  validatedEvent,
              },
              {
                attempts:
                  options.retries ??
                  3,
              }
            );

            return;
          }

          /**
           * Direct Handler
           */

          await withTimeout(
            Promise.resolve(
              handler(
                validatedEvent
              )
            ),
            options.timeoutMs ??
              MAX_HANDLER_TIMEOUT_MS
          );

          trackApiRequest(
            "EVENT_SUBSCRIBER",
            validatedEvent.type,
            200,
            performance.now() -
              startedAt
          );

          logger.debug({
            message:
              "Event processed successfully",

            subscriptionId,

            eventType:
              validatedEvent.type,
          });
        } catch (error) {
          logger.error({
            message:
              "Event handler failed",

            subscriptionId,

            eventType:
              event.type,

            error,
          });

          throw error;
        }
      };

    /**
     * Register Listener
     */

    eventBus.on(
      eventType,
      wrappedHandler
    );

    /**
     * Save Registry
     */

    subscriptionRegistry.set(
      subscriptionId,
      {
        eventType,

        handler:
          wrappedHandler,

        options,
      }
    );

    logger.info({
      message:
        "Event subscriber registered",

      subscriptionId,

      eventType,
    });

    return {
      id:
        subscriptionId,

      eventType,

      createdAt:
        new Date(),

      active: true,
    };
  };

/* =========================================================
 * Subscribe Once
 * ========================================================= */

export const subscribeOnce =
  (
    eventType:
      | EventType
      | "*",
    handler: EventHandler
  ): EventSubscription => {
    const subscription =
      subscribe(
        eventType,
        async (
          event
        ) => {
          await handler(
            event
          );

          unsubscribe(
            subscription.id
          );
        }
      );

    return subscription;
  };

/* =========================================================
 * Unsubscribe
 * ========================================================= */

export const unsubscribe =
  (
    subscriptionId: string
  ): boolean => {
    const subscription =
      subscriptionRegistry.get(
        subscriptionId
      );

    if (
      !subscription
    ) {
      return false;
    }

    eventBus.off(
      subscription.eventType,
      subscription.handler
    );

    subscriptionRegistry.delete(
      subscriptionId
    );

    logger.info({
      message:
        "Event subscriber removed",

      subscriptionId,
    });

    return true;
  };

/* =========================================================
 * Wildcard Subscribe
 * ========================================================= */

export const subscribeAll =
  (
    handler: EventHandler,
    options?: EventHandlerOptions
  ): EventSubscription => {
    return subscribe(
      "*",
      handler,
      options
    );
  };

/* =========================================================
 * Filtered Subscription
 * ========================================================= */

export const subscribeFiltered =
  (
    eventType:
      | EventType
      | "*",
    filter: (
      event: GenericEvent
    ) => boolean,
    handler: EventHandler,
    options?: EventHandlerOptions
  ): EventSubscription => {
    return subscribe(
      eventType,
      async (
        event
      ) => {
        if (
          filter(
            event
          )
        ) {
          await handler(
            event
          );
        }
      },
      options
    );
  };

/* =========================================================
 * Subscription Metrics
 * ========================================================= */

export const getSubscriptions =
  (): EventSubscription[] => {
    return Array.from(
      subscriptionRegistry.entries()
    ).map(
      ([
        id,
        value,
      ]) => ({
        id,

        eventType:
          value.eventType,

        createdAt:
          new Date(),

        active: true,
      })
    );
  };

export const getSubscriptionCount =
  (): number => {
    return subscriptionRegistry.size;
  };

/* =========================================================
 * Clear Subscriptions
 * ========================================================= */

export const clearSubscriptions =
  (): void => {
    for (const [
      subscriptionId,
      subscription,
    ] of subscriptionRegistry.entries()) {
      eventBus.off(
        subscription.eventType,
        subscription.handler
      );

      subscriptionRegistry.delete(
        subscriptionId
      );
    }

    logger.warn({
      message:
        "All event subscriptions cleared",
    });
  };

/* =========================================================
 * Health Check
 * ========================================================= */

export const checkSubscriberHealth =
  async (): Promise<{
    healthy: boolean;

    activeSubscriptions: number;
  }> => {
    return {
      healthy: true,

      activeSubscriptions:
        getSubscriptionCount(),
    };
  };

/* =========================================================
 * Event Stream Helper
 * ========================================================= */

export const createEventStream =
  (
    eventType:
      | EventType
      | "*"
  ): EventEmitter => {
    const stream =
      new EventEmitter();

    subscribe(
      eventType,
      (
        event
      ) => {
        stream.emit(
          "data",
          event
        );
      }
    );

    return stream;
  };

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  subscribe,

  subscribeOnce,

  subscribeAll,

  subscribeFiltered,

  unsubscribe,

  getSubscriptions,

  getSubscriptionCount,

  clearSubscriptions,

  createEventStream,

  checkSubscriberHealth,
};