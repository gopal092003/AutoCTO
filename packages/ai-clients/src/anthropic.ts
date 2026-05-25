/* =========================================================
 * AutoCTO Anthropic Client
 * ========================================================= */

import Anthropic from "@anthropic-ai/sdk";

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

const ANTHROPIC_API_KEY =
  process.env
    .ANTHROPIC_API_KEY;

const DEFAULT_MODEL =
  process.env
    .ANTHROPIC_MODEL ??
  "claude-3-7-sonnet-latest";

const MAX_TOKENS =
  Number(
    process.env
      .ANTHROPIC_MAX_TOKENS ??
      4096
  );

const TEMPERATURE =
  Number(
    process.env
      .ANTHROPIC_TEMPERATURE ??
      0.7
  );

const ENABLE_RESPONSE_CACHE =
  process.env
    .AI_CACHE_RESPONSES !==
  "false";

/* =========================================================
 * Anthropic Client
 * ========================================================= */

export const anthropic =
  new Anthropic({
    apiKey:
      ANTHROPIC_API_KEY,
  });

/* =========================================================
 * Types
 * ========================================================= */

export interface AnthropicMessage {
  role:
    | "user"
    | "assistant";

  content: string;
}

export interface AnthropicCompletionOptions {
  model?: string;

  maxTokens?: number;

  temperature?: number;

  system?: string;

  cache?: boolean;

  metadata?: Record<
    string,
    unknown
  >;
}

export interface AnthropicCompletionResult {
  content: string;

  model: string;

  inputTokens: number;

  outputTokens: number;

  stopReason:
    | string
    | null;

  cached: boolean;

  latencyMs: number;
}

/* =========================================================
 * Cache Helpers
 * ========================================================= */

const buildCacheKey = (
  messages: AnthropicMessage[],
  options: AnthropicCompletionOptions
): string => {
  return [
    "anthropic",

    options.model ??
      DEFAULT_MODEL,

    JSON.stringify(
      messages
    ),

    options.system ??
      "",
  ].join(":");
};

/* =========================================================
 * Completion
 * ========================================================= */

export const createCompletion =
  async (
    messages: AnthropicMessage[],
    options: AnthropicCompletionOptions = {}
  ): Promise<AnthropicCompletionResult> => {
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
        await cacheGet<AnthropicCompletionResult>(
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
            return anthropic.messages.create(
              {
                model:
                  options.model ??
                  DEFAULT_MODEL,

                max_tokens:
                  options.maxTokens ??
                  MAX_TOKENS,

                temperature:
                  options.temperature ??
                  TEMPERATURE,

                system:
                  options.system,

                messages:
                  sanitizedMessages,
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

      const content =
        response.content
          .map(
            (
              part
            ) =>
              "text" in part
                ? part.text
                : ""
          )
          .join("\n");

      const result: AnthropicCompletionResult =
        {
          content,

          model:
            response.model,

          inputTokens:
            response.usage
              .input_tokens,

          outputTokens:
            response.usage
              .output_tokens,

          stopReason:
            response.stop_reason,

          cached: false,

          latencyMs:
            performance.now() -
            startedAt,
        };

      /**
       * Metrics
       */

      trackApiRequest(
        "ANTHROPIC",
        "completion",
        200,
        result.latencyMs
      );

      trackAiTokenUsage(
        "anthropic",
        result.model,
        result.inputTokens,
        result.outputTokens
      );

      /**
       * Cache Response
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
          "Anthropic completion generated",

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
          "Anthropic completion failed",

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
    options: AnthropicCompletionOptions = {}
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
 * Streaming
 * ========================================================= */

export const streamCompletion =
  async (
    messages: AnthropicMessage[],
    options: AnthropicCompletionOptions = {}
  ) => {
    return anthropic.messages.stream(
      {
        model:
          options.model ??
          DEFAULT_MODEL,

        max_tokens:
          options.maxTokens ??
          MAX_TOKENS,

        temperature:
          options.temperature ??
          TEMPERATURE,

        system:
          options.system,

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
      }
    );
  };

/* =========================================================
 * JSON Generation
 * ========================================================= */

export const generateJson =
  async <
    T,
  >(
    prompt: string,
    options: AnthropicCompletionOptions = {}
  ): Promise<T> => {
    const response =
      await generateText(
        `
Return ONLY valid JSON.

${prompt}
        `,
        {
          ...options,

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
          "Failed to parse Anthropic JSON response",

        response,

        error,
      });

      throw new Error(
        "Invalid JSON response from Anthropic"
      );
    }
  };

/* =========================================================
 * Embedding-like Token Estimate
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
 * Model Info
 * ========================================================= */

export const MODELS = {
  CLAUDE_3_7_SONNET:
    "claude-3-7-sonnet-latest",

  CLAUDE_3_5_SONNET:
    "claude-3-5-sonnet-latest",

  CLAUDE_3_5_HAIKU:
    "claude-3-5-haiku-latest",

  CLAUDE_3_OPUS:
    "claude-3-opus-latest",
} as const;

/* =========================================================
 * Health Check
 * ========================================================= */

export const checkAnthropicHealth =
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
  anthropic,

  MODELS,

  createCompletion,

  generateText,

  generateJson,

  streamCompletion,

  estimateTokens,

  checkAnthropicHealth,
};