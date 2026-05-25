/* =========================================================
 * AutoCTO Event Publisher
 * ========================================================= */

import EventEmitter from "eventemitter3";

import {
  nanoid,
} from "nanoid";

import {
  logger,
} from "@autocto/logger";

import {
  trackApiRequest,
} from "@autocto/telemetry";

import {
  publishEvent as publishKafkaEvent,
} from "@autocto/queue/src/kafka_producer";

import {
  cacheSet,
} from "@autocto/cache/src/redis";

import {
  genericEventSchema,
  type GenericEvent,
  type EventType,
  type EventPriority,
  type EventSource,
} from "./schemas";

/* =========================================================
 * Local Event Bus
 * ========================================================= */

export const eventBus =
  new EventEmitter();

/* =========================================================
 * Constants
 * ========================================================= */

const EVENT_CACHE_TTL =
  Number(
    process.env
      .EVENT_CACHE_TTL ??
      3600
  );

const ENABLE_KAFKA =
  process.env
    .ENABLE_KAFKA_EVENTS !==
  "false";

const ENABLE_EVENT_CACHE =
  process.env
    .ENABLE_EVENT_CACHE !==
  "false";

/* =========================================================
 * Types
 * ========================================================= */

export interface PublishOptions {
  async?: boolean;

  persist?: boolean;

  broadcast?: boolean;

  topic?: string;
}

export interface PublishResult {
  eventId: string;

  published: boolean;

  latencyMs: number;
}

/* =========================================================
 * Helpers
 * ========================================================= */

const buildTopicName = (
  type: EventType
): string => {
  return type
    .split(".")[0]
    .concat(".events");
};

const buildEventCacheKey =
  (
    eventId: string
  ): string => {
    return `event:${eventId}`;
  };

/* =========================================================
 * Create Event
 * ========================================================= */

export const createEvent =
  <
    T = Record<
      string,
      unknown
    >,
  >(
    type: EventType,
    payload: T,
    options?: {
      source?: EventSource;

      priority?: EventPriority;

      organizationId?: string;

      userId?: string;

      metadata?: Record<
        string,
        unknown
      >;
    }
  ): GenericEvent => {
    return genericEventSchema.parse(
      {
        id: crypto.randomUUID(),

        type,

        source:
          options?.source ??
          "internal",

        priority:
          options?.priority ??
          "NORMAL",

        timestamp:
          new Date(),

        organizationId:
          options?.organizationId,

        userId:
          options?.userId,

        metadata: {
          correlationId:
            nanoid(),

          ...options?.metadata,
        },

        payload,
      }
    );
  };

/* =========================================================
 * Publish Event
 * ========================================================= */

export const publishEvent =
  async (
    event: GenericEvent,
    options: PublishOptions = {}
  ): Promise<PublishResult> => {
    const startedAt =
      performance.now();

    try {
      /**
       * Validate Event
       */

      const validatedEvent =
        genericEventSchema.parse(
          event
        );

      /**
       * Local Event Bus
       */

      eventBus.emit(
        validatedEvent.type,
        validatedEvent
      );

      eventBus.emit(
        "*",
        validatedEvent
      );

      /**
       * Kafka Broadcast
       */

      if (
        ENABLE_KAFKA &&
        options.broadcast !==
          false
      ) {
        await publishKafkaEvent(
          options.topic ??
            buildTopicName(
              validatedEvent.type
            ),
          {
            id:
              validatedEvent.id,

            type:
              validatedEvent.type,

            source:
              validatedEvent.source,

            organizationId:
              validatedEvent.organizationId,

            userId:
              validatedEvent.userId,

            metadata:
              validatedEvent.metadata,

            payload:
              validatedEvent.payload,
          }
        );
      }

      /**
       * Event Persistence
       */

      if (
        ENABLE_EVENT_CACHE &&
        options.persist !==
          false
      ) {
        await cacheSet(
          buildEventCacheKey(
            validatedEvent.id
          ),
          validatedEvent,
          EVENT_CACHE_TTL
        );
      }

      const latencyMs =
        performance.now() -
        startedAt;

      /**
       * Metrics
       */

      trackApiRequest(
        "EVENTS",
        validatedEvent.type,
        200,
        latencyMs
      );

      logger.info({
        message:
          "Event published",

        eventId:
          validatedEvent.id,

        type:
          validatedEvent.type,

        latencyMs,
      });

      return {
        eventId:
          validatedEvent.id,

        published: true,

        latencyMs,
      };
    } catch (error) {
      logger.error({
        message:
          "Failed to publish event",

        eventType:
          event.type,

        error,
      });

      throw error;
    }
  };

/* =========================================================
 * Async Publish
 * ========================================================= */

export const publishAsync =
  (
    event: GenericEvent,
    options?: PublishOptions
  ): void => {
    void publishEvent(
      event,
      {
        async: true,

        ...options,
      }
    ).catch(
      (
        error
      ) => {
        logger.error({
          message:
            "Async event publish failed",

          eventType:
            event.type,

          error,
        });
      }
    );
  };

/* =========================================================
 * Convenience Publisher
 * ========================================================= */

export const emitEvent =
  async <
    T = Record<
      string,
      unknown
    >,
  >(
    type: EventType,
    payload: T,
    options?: {
      source?: EventSource;

      priority?: EventPriority;

      organizationId?: string;

      userId?: string;

      metadata?: Record<
        string,
        unknown
      >;
    }
  ): Promise<PublishResult> => {
    const event =
      createEvent(
        type,
        payload,
        options
      );

    return publishEvent(
      event
    );
  };

/* =========================================================
 * Batch Publish
 * ========================================================= */

export const publishBatch =
  async (
    events: GenericEvent[]
  ): Promise<
    PublishResult[]
  > => {
    return Promise.all(
      events.map(
        async (
          event
        ) =>
          publishEvent(
            event
          )
      )
    );
  };

/* =========================================================
 * Delayed Publish
 * ========================================================= */

export const publishDelayed =
  (
    event: GenericEvent,
    delayMs: number
  ): Promise<void> => {
    return new Promise(
      (
        resolve,
        reject
      ) => {
        setTimeout(
          () => {
            void publishEvent(
              event
            )
              .then(
                () =>
                  resolve()
              )
              .catch(
                reject
              );
          },
          delayMs
        );
      }
    );
  };

/* =========================================================
 * Event Listeners
 * ========================================================= */

export const subscribe =
  (
    eventType:
      | EventType
      | "*",
    listener: (
      event: GenericEvent
    ) => void
  ): void => {
    eventBus.on(
      eventType,
      listener
    );

    logger.debug({
      message:
        "Event listener subscribed",

      eventType,
    });
  };

export const unsubscribe =
  (
    eventType:
      | EventType
      | "*",
    listener: (
      event: GenericEvent
    ) => void
  ): void => {
    eventBus.off(
      eventType,
      listener
    );

    logger.debug({
      message:
        "Event listener unsubscribed",

      eventType,
    });
  };

export const once =
  (
    eventType:
      | EventType
      | "*",
    listener: (
      event: GenericEvent
    ) => void
  ): void => {
    eventBus.once(
      eventType,
      listener
    );
  };

/* =========================================================
 * Event Metrics
 * ========================================================= */

export const getListenerCount =
  (
    eventType?:
      | EventType
      | "*"
  ): number => {
    if (!eventType) {
      return eventBus
        .eventNames()
        .reduce(
          (
            total,
            event
          ) =>
            total +
            eventBus.listenerCount(
              String(
                event
              )
            ),
          0
        );
    }

    return eventBus.listenerCount(
      eventType
    );
  };

export const getRegisteredEvents =
  (): string[] => {
    return eventBus
      .eventNames()
      .map(
        String
      );
  };

/* =========================================================
 * Remove All Listeners
 * ========================================================= */

export const clearListeners =
  (
    eventType?:
      | EventType
      | "*"
  ): void => {
    if (eventType) {
      eventBus.removeAllListeners(
        eventType
      );

      return;
    }

    eventBus.removeAllListeners();
  };

/* =========================================================
 * Health Check
 * ========================================================= */

export const checkEventBusHealth =
  async (): Promise<{
    healthy: boolean;

    listeners: number;

    registeredEvents: number;
  }> => {
    return {
      healthy: true,

      listeners:
        getListenerCount(),

      registeredEvents:
        getRegisteredEvents()
          .length,
    };
  };

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  eventBus,

  createEvent,

  publishEvent,

  publishAsync,

  emitEvent,

  publishBatch,

  publishDelayed,

  subscribe,

  unsubscribe,

  once,

  clearListeners,

  getListenerCount,

  getRegisteredEvents,

  checkEventBusHealth,
};