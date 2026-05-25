/* =========================================================
 * AutoCTO Kafka Producer
 * ========================================================= */

import {
  Kafka,
  CompressionTypes,
  logLevel,
  type Producer,
  type ProducerRecord,
  type Message,
} from "kafkajs";

import {
  logger,
} from "@autocto/logger";

import {
  trackApiRequest,
} from "@autocto/telemetry";

/* =========================================================
 * Environment
 * ========================================================= */

const KAFKA_BROKERS =
  (
    process.env
      .KAFKA_BROKERS ??
    "localhost:9092"
  )
    .split(",");

const KAFKA_CLIENT_ID =
  process.env
    .KAFKA_CLIENT_ID ??
  "autocto";

const KAFKA_SSL =
  process.env.KAFKA_SSL ===
  "true";

const KAFKA_USERNAME =
  process.env
    .KAFKA_USERNAME;

const KAFKA_PASSWORD =
  process.env
    .KAFKA_PASSWORD;

const ENABLE_IDEMPOTENCE =
  process.env
    .KAFKA_ENABLE_IDEMPOTENCE !==
  "false";

/* =========================================================
 * Kafka Instance
 * ========================================================= */

export const kafka =
  new Kafka({
    clientId:
      KAFKA_CLIENT_ID,

    brokers:
      KAFKA_BROKERS,

    ssl: KAFKA_SSL,

    sasl:
      KAFKA_USERNAME &&
      KAFKA_PASSWORD
        ? {
            mechanism:
              "plain",

            username:
              KAFKA_USERNAME,

            password:
              KAFKA_PASSWORD,
          }
        : undefined,

    logLevel:
      process.env
        .NODE_ENV ===
      "development"
        ? logLevel.INFO
        : logLevel.ERROR,
  });

/* =========================================================
 * Producer Singleton
 * ========================================================= */

let producer:
  | Producer
  | null = null;

let producerConnected =
  false;

/* =========================================================
 * Types
 * ========================================================= */

export interface KafkaEvent<
  T = unknown,
> {
  id?: string;

  type: string;

  source?: string;

  timestamp?: string;

  organizationId?: string;

  userId?: string;

  metadata?: Record<
    string,
    unknown
  >;

  payload: T;
}

export interface PublishOptions {
  key?: string;

  headers?: Record<
    string,
    string
  >;

  compression?: CompressionTypes;
}

/* =========================================================
 * Producer Factory
 * ========================================================= */

export const getProducer =
  async (): Promise<Producer> => {
    if (producer) {
      return producer;
    }

    producer =
      kafka.producer({
        allowAutoTopicCreation:
          true,

        idempotent:
          ENABLE_IDEMPOTENCE,

        maxInFlightRequests:
          1,

        retry: {
          retries: 5,

          initialRetryTime: 300,
        },
      });

    return producer;
  };

/* =========================================================
 * Connection Management
 * ========================================================= */

export const connectProducer =
  async (): Promise<void> => {
    if (
      producerConnected
    ) {
      return;
    }

    try {
      const instance =
        await getProducer();

      await instance.connect();

      producerConnected =
        true;

      logger.info({
        message:
          "Kafka producer connected",

        brokers:
          KAFKA_BROKERS,
      });
    } catch (error) {
      logger.error({
        message:
          "Kafka producer connection failed",

        error,
      });

      throw error;
    }
  };

export const disconnectProducer =
  async (): Promise<void> => {
    if (
      !producer ||
      !producerConnected
    ) {
      return;
    }

    try {
      await producer.disconnect();

      producerConnected =
        false;

      logger.info({
        message:
          "Kafka producer disconnected",
      });
    } catch (error) {
      logger.error({
        message:
          "Kafka producer disconnect failed",

        error,
      });

      throw error;
    }
  };

/* =========================================================
 * Message Helpers
 * ========================================================= */

export const buildMessage =
  (
    event: KafkaEvent,
    options: PublishOptions = {}
  ): Message => {
    return {
      key:
        options.key ??
        event.id,

      value:
        JSON.stringify({
          ...event,

          timestamp:
            event.timestamp ??
            new Date().toISOString(),
        }),

      headers:
        options.headers,
    };
  };

/* =========================================================
 * Publish Event
 * ========================================================= */

export const publishEvent =
  async <
    T = unknown,
  >(
    topic: string,
    event: KafkaEvent<T>,
    options: PublishOptions = {}
  ): Promise<void> => {
    const startedAt =
      performance.now();

    try {
      await connectProducer();

      const instance =
        await getProducer();

      const record: ProducerRecord =
        {
          topic,

          compression:
            options.compression ??
            CompressionTypes.GZIP,

          messages: [
            buildMessage(
              event,
              options
            ),
          ],
        };

      await instance.send(
        record
      );

      trackApiRequest(
        "KAFKA",
        "publish",
        200,
        performance.now() -
          startedAt
      );

      logger.info({
        message:
          "Kafka event published",

        topic,

        eventType:
          event.type,

        eventId:
          event.id,
      });
    } catch (error) {
      logger.error({
        message:
          "Kafka publish failed",

        topic,

        eventType:
          event.type,

        error,
      });

      throw error;
    }
  };

/* =========================================================
 * Batch Publish
 * ========================================================= */

export const publishBatch =
  async <
    T = unknown,
  >(
    topic: string,
    events: KafkaEvent<T>[],
    options: PublishOptions = {}
  ): Promise<void> => {
    if (
      events.length === 0
    ) {
      return;
    }

    try {
      await connectProducer();

      const instance =
        await getProducer();

      const record: ProducerRecord =
        {
          topic,

          compression:
            options.compression ??
            CompressionTypes.GZIP,

          messages:
            events.map(
              (
                event
              ) =>
                buildMessage(
                  event,
                  options
                )
            ),
        };

      await instance.send(
        record
      );

      logger.info({
        message:
          "Kafka batch published",

        topic,

        count:
          events.length,
      });
    } catch (error) {
      logger.error({
        message:
          "Kafka batch publish failed",

        topic,

        count:
          events.length,

        error,
      });

      throw error;
    }
  };

/* =========================================================
 * Topic Helpers
 * ========================================================= */

export const topicNames = {
  /**
   * Auth
   */

  AUTH_EVENTS:
    "auth.events",

  SESSION_EVENTS:
    "session.events",

  /**
   * Projects
   */

  PROJECT_EVENTS:
    "project.events",

  WORKFLOW_EVENTS:
    "workflow.events",

  AGENT_EVENTS:
    "agent.events",

  /**
   * Deployments
   */

  DEPLOYMENT_EVENTS:
    "deployment.events",

  /**
   * Audit & Telemetry
   */

  AUDIT_EVENTS:
    "audit.events",

  TELEMETRY_EVENTS:
    "telemetry.events",

  /**
   * Notifications
   */

  NOTIFICATION_EVENTS:
    "notification.events",

  /**
   * Billing
   */

  BILLING_EVENTS:
    "billing.events",
} as const;

/* =========================================================
 * Event Factory Helpers
 * ========================================================= */

export const createEvent =
  <
    T = unknown,
  >(
    type: string,
    payload: T,
    metadata?: Partial<
      KafkaEvent
    >
  ): KafkaEvent<T> => {
    return {
      id: crypto.randomUUID(),

      type,

      payload,

      timestamp:
        new Date().toISOString(),

      source:
        KAFKA_CLIENT_ID,

      organizationId:
        metadata?.organizationId,

      userId:
        metadata?.userId,

      metadata:
        metadata?.metadata,
    };
  };

/* =========================================================
 * Fire & Forget Publish
 * ========================================================= */

export const publishAsync =
  <
    T = unknown,
  >(
    topic: string,
    event: KafkaEvent<T>,
    options?: PublishOptions
  ): void => {
    void publishEvent(
      topic,
      event,
      options
    ).catch(
      (
        error
      ) => {
        logger.error({
          message:
            "Async Kafka publish failed",

          topic,

          eventType:
            event.type,

          error,
        });
      }
    );
  };

/* =========================================================
 * Health Check
 * ========================================================= */

export const checkKafkaHealth =
  async (): Promise<{
    healthy: boolean;

    latencyMs: number;
  }> => {
    const startedAt =
      performance.now();

    try {
      await connectProducer();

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
 * Graceful Shutdown
 * ========================================================= */

process.on(
  "SIGINT",
  async () => {
    await disconnectProducer();

    process.exit(0);
  }
);

process.on(
  "SIGTERM",
  async () => {
    await disconnectProducer();

    process.exit(0);
  }
);

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  kafka,

  topicNames,

  connectProducer,

  disconnectProducer,

  publishEvent,

  publishBatch,

  publishAsync,

  createEvent,

  checkKafkaHealth,
};