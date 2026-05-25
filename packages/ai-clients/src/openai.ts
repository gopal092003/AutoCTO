/* =========================================================
 * AutoCTO OpenAI Client
 * ========================================================= */

import OpenAI from "openai";

import pRetry from "p-retry";

import {
  logger,
} from "@autocto/logger";

import {
  trackApiRequest,
  trackAiTokenUsage,
} from "@autocto/telemetry";

import {
  sanitizePrompt,
} from "@autocto/security/src/sanitizer";

import {
  cacheGet,
  cacheSet,
} from "@autocto/cache/src/redis";

/* =========================================================
 * Environment
 * ========================================================= */

const OPENAI_API_KEY =
  process.env.OPENAI_API_KEY;

const OPENAI_BASE_URL =
  process.env.OPENAI_BASE_URL;

const DEFAULT_MODEL =
  process.env.OPENAI_MODEL ??
  "gpt-4.1-mini";

const DEFAULT_EMBEDDING_MODEL =
  process.env
    .OPENAI_EMBEDDING_MODEL ??
  "text-embedding-3-small";

const MAX_TOKENS =
  Number(
    process.env
      .OPENAI_MAX_TOKENS ??
      4096
  );

const TEMPERATURE =
  Number(
    process.env
      .OPENAI_TEMPERATURE ??
      0.7
  );

const ENABLE_RESPONSE_CACHE =
  process.env
    .AI_CACHE_RESPONSES !==
  "false";

/* =========================================================
 * OpenAI Client
 * ========================================================= */

export const openai =
  new OpenAI({
    apiKey:
      OPENAI_API_KEY,

    baseURL:
      OPENAI_BASE_URL,
  });

/* =========================================================
 * Types
 * ========================================================= */

export interface OpenAIMessage {
  role:
    | "system"
    | "user"
    | "assistant"
    | "tool";

  content: string;
}

export interface OpenAICompletionOptions {
  model?: string;

  temperature?: number;

  maxTokens?: number;

  cache?: boolean;

  json?: boolean;

  metadata?: Record<
    string,
    unknown
  >;
}

export interface OpenAICompletionResult {
  content: string;

  model: string;

  inputTokens: number;

  outputTokens: number;

  finishReason:
    | string
    | null;

  cached: boolean;

  latencyMs: number;
}

export interface EmbeddingResult {
  embedding: number[];

  model: string;

  tokens: number;
}

/* =========================================================
 * Cache Helpers
 * ========================================================= */

const buildCacheKey = (
  messages: OpenAIMessage[],
  options: OpenAICompletionOptions
): string => {
  return [
    "openai",

    options.model ??
      DEFAULT_MODEL,

    JSON.stringify(
      messages
    ),

    options.json
      ? "json"
      : "text",
  ].join(":");
};

/* =========================================================
 * Completion
 * ========================================================= */

export const createCompletion =
  async (
    messages: OpenAIMessage[],
    options: OpenAICompletionOptions = {}
  ): Promise<OpenAICompletionResult> => {
    const startedAt =
      performance.now();

    const sanitizedMessages =
      messages.map(
        (
          message
        ) => ({
          ...message,

          content:
            sanitizePrompt(
              message.content
            ),
        })
      );

    const cacheKey =
      buildCacheKey(
        sanitizedMessages,
        options
      );

    /**
     * Cache Lookup
     */

    if (
      ENABLE_RESPONSE_CACHE &&
      options.cache !==
        false
    ) {
      const cached =
        await cacheGet<OpenAICompletionResult>(
          cacheKey
        );

      if (cached) {
        return {
          ...cached,

          cached: true,
        };
      }
    }

    try {
      const response =
        await pRetry(
          async () => {
            return openai.chat.completions.create(
              {
                model:
                  options.model ??
                  DEFAULT_MODEL,

                messages:
                  sanitizedMessages,

                temperature:
                  options.temperature ??
                  TEMPERATURE,

                max_tokens:
                  options.maxTokens ??
                  MAX_TOKENS,

                response_format:
                  options.json
                    ? {
                        type:
                          "json_object",
                      }
                    : undefined,
              }
            );
          },
          {
            retries: 3,

            factor: 2,

            minTimeout:
              1000,
          }
        );

      const choice =
        response.choices[0];

      const result: OpenAICompletionResult =
        {
          content:
            choice.message
              .content ?? "",

          model:
            response.model,

          inputTokens:
            response.usage
              ?.prompt_tokens ??
            0,

          outputTokens:
            response.usage
              ?.completion_tokens ??
            0,

          finishReason:
            choice.finish_reason,

          cached: false,

          latencyMs:
            performance.now() -
            startedAt,
        };

      /**
       * Metrics
       */

      trackApiRequest(
        "OPENAI",
        "completion",
        200,
        result.latencyMs
      );

      trackAiTokenUsage(
        "openai",
        result.model,
        result.inputTokens,
        result.outputTokens
      );

      /**
       * Cache Result
       */

      if (
        ENABLE_RESPONSE_CACHE &&
        options.cache !==
          false
      ) {
        await cacheSet(
          cacheKey,
          result,
          60 * 60
        );
      }

      logger.info({
        message:
          "OpenAI completion generated",

        model:
          result.model,

        inputTokens:
          result.inputTokens,

        outputTokens:
          result.outputTokens,

        latencyMs:
          result.latencyMs,
      });

      return result;
    } catch (error) {
      logger.error({
        message:
          "OpenAI completion failed",

        error,
      });

      throw error;
    }
  };

/* =========================================================
 * Simple Prompt Helper
 * ========================================================= */

export const generateText =
  async (
    prompt: string,
    options: OpenAICompletionOptions = {}
  ): Promise<string> => {
    const result =
      await createCompletion(
        [
          {
            role: "user",

            content:
              prompt,
          },
        ],
        options
      );

    return result.content;
  };

/* =========================================================
 * JSON Generation
 * ========================================================= */

export const generateJson =
  async <
    T,
  >(
    prompt: string,
    options: OpenAICompletionOptions = {}
  ): Promise<T> => {
    const response =
      await generateText(
        prompt,
        {
          ...options,

          json: true,

          temperature: 0,
        }
      );

    try {
      return JSON.parse(
        response
      ) as T;
    } catch (error) {
      logger.error({
        message:
          "Failed to parse OpenAI JSON response",

        response,

        error,
      });

      throw new Error(
        "Invalid JSON response from OpenAI"
      );
    }
  };

/* =========================================================
 * Streaming
 * ========================================================= */

export const streamCompletion =
  async (
    messages: OpenAIMessage[],
    options: OpenAICompletionOptions = {}
  ) => {
    return openai.chat.completions.create(
      {
        model:
          options.model ??
          DEFAULT_MODEL,

        messages:
          messages.map(
            (
              message
            ) => ({
              ...message,

              content:
                sanitizePrompt(
                  message.content
                ),
            })
          ),

        temperature:
          options.temperature ??
          TEMPERATURE,

        max_tokens:
          options.maxTokens ??
          MAX_TOKENS,

        stream: true,
      }
    );
  };

/* =========================================================
 * Embeddings
 * ========================================================= */

export const createEmbedding =
  async (
    input: string,
    model =
      DEFAULT_EMBEDDING_MODEL
  ): Promise<EmbeddingResult> => {
    const sanitized =
      sanitizePrompt(
        input
      );

    try {
      const response =
        await openai.embeddings.create(
          {
            model,

            input:
              sanitized,
          }
        );

      return {
        embedding:
          response.data[0]
            ?.embedding ??
          [],

        model:
          response.model,

        tokens:
          response.usage
            ?.total_tokens ??
          0,
      };
    } catch (error) {
      logger.error({
        message:
          "OpenAI embedding generation failed",

        error,
      });

      throw error;
    }
  };

/* =========================================================
 * Moderation
 * ========================================================= */

export const moderateContent =
  async (
    input: string
  ): Promise<{
    flagged: boolean;

    categories: Record<
      string,
      boolean
    >;
  }> => {
    const response =
      await openai.moderations.create(
        {
          input,
        }
      );

    const result =
      response.results[0];

    return {
      flagged:
        result?.flagged ??
        false,

      categories:
        result
          ?.categories as Record<
          string,
          boolean
        >,
    };
  };

/* =========================================================
 * Token Estimation
 * ========================================================= */

export const estimateTokens =
  (
    text: string
  ): number => {
    return Math.ceil(
      text.length / 4
    );
  };

/* =========================================================
 * Models
 * ========================================================= */

export const MODELS = {
  GPT_4_1:
    "gpt-4.1",

  GPT_4_1_MINI:
    "gpt-4.1-mini",

  GPT_4O:
    "gpt-4o",

  GPT_4O_MINI:
    "gpt-4o-mini",

  O4_MINI:
    "o4-mini",

  TEXT_EMBEDDING_SMALL:
    "text-embedding-3-small",

  TEXT_EMBEDDING_LARGE:
    "text-embedding-3-large",
} as const;

/* =========================================================
 * Health Check
 * ========================================================= */

export const checkOpenAIHealth =
  async (): Promise<{
    healthy: boolean;

    latencyMs: number;
  }> => {
    const startedAt =
      performance.now();

    try {
      await generateText(
        "ping",
        {
          maxTokens: 5,

          temperature: 0,

          cache: false,
        }
      );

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
 * Default Export
 * ========================================================= */

export default {
  openai,

  MODELS,

  createCompletion,

  generateText,

  generateJson,

  streamCompletion,

  createEmbedding,

  moderateContent,

  estimateTokens,

  checkOpenAIHealth,
};