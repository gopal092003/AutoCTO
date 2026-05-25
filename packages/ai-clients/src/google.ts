/* =========================================================
 * AutoCTO Google Gemini Client
 * ========================================================= */

import {
  GoogleGenerativeAI,
  HarmCategory,
  HarmBlockThreshold,
  type GenerativeModel,
} from "@google/generative-ai";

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

const GOOGLE_API_KEY =
  process.env.GOOGLE_API_KEY;

const DEFAULT_MODEL =
  process.env.GOOGLE_MODEL ??
  "gemini-1.5-pro";

const TEMPERATURE =
  Number(
    process.env
      .GOOGLE_TEMPERATURE ??
      0.7
  );

const MAX_OUTPUT_TOKENS =
  Number(
    process.env
      .GOOGLE_MAX_TOKENS ??
      4096
  );

const ENABLE_RESPONSE_CACHE =
  process.env
    .AI_CACHE_RESPONSES !==
  "false";

/* =========================================================
 * Google AI Client
 * ========================================================= */

export const googleAI =
  new GoogleGenerativeAI(
    GOOGLE_API_KEY ?? ""
  );

/* =========================================================
 * Types
 * ========================================================= */

export interface GoogleMessage {
  role:
    | "user"
    | "model";

  content: string;
}

export interface GoogleCompletionOptions {
  model?: string;

  temperature?: number;

  maxTokens?: number;

  systemInstruction?: string;

  cache?: boolean;

  metadata?: Record<
    string,
    unknown
  >;
}

export interface GoogleCompletionResult {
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

/* =========================================================
 * Safety Settings
 * ========================================================= */

const SAFETY_SETTINGS = [
  {
    category:
      HarmCategory.HARM_CATEGORY_HARASSMENT,

    threshold:
      HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
  },

  {
    category:
      HarmCategory.HARM_CATEGORY_HATE_SPEECH,

    threshold:
      HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
  },

  {
    category:
      HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,

    threshold:
      HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
  },

  {
    category:
      HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,

    threshold:
      HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
  },
];

/* =========================================================
 * Helpers
 * ========================================================= */

const buildCacheKey = (
  messages: GoogleMessage[],
  options: GoogleCompletionOptions
): string => {
  return [
    "google",

    options.model ??
      DEFAULT_MODEL,

    JSON.stringify(
      messages
    ),

    options.systemInstruction ??
      "",
  ].join(":");
};

const getModel = (
  modelName?: string,
  systemInstruction?: string
): GenerativeModel => {
  return googleAI.getGenerativeModel(
    {
      model:
        modelName ??
        DEFAULT_MODEL,

      systemInstruction,

      safetySettings:
        SAFETY_SETTINGS,
    }
  );
};

/* =========================================================
 * Completion
 * ========================================================= */

export const createCompletion =
  async (
    messages: GoogleMessage[],
    options: GoogleCompletionOptions = {}
  ): Promise<GoogleCompletionResult> => {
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
        await cacheGet<GoogleCompletionResult>(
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
      const model =
        getModel(
          options.model,
          options.systemInstruction
        );

      const prompt =
        sanitizedMessages
          .map(
            (
              message
            ) =>
              `${message.role}: ${message.content}`
          )
          .join("\n");

      const response =
        await pRetry(
          async () => {
            return model.generateContent(
              {
                contents: [
                  {
                    role:
                      "user",

                    parts: [
                      {
                        text: prompt,
                      },
                    ],
                  },
                ],

                generationConfig:
                  {
                    temperature:
                      options.temperature ??
                      TEMPERATURE,

                    maxOutputTokens:
                      options.maxTokens ??
                      MAX_OUTPUT_TOKENS,
                  },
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

      const text =
        response.response.text();

      const usage =
        response.response
          .usageMetadata;

      const result: GoogleCompletionResult =
        {
          content: text,

          model:
            options.model ??
            DEFAULT_MODEL,

          inputTokens:
            usage
              ?.promptTokenCount ??
            0,

          outputTokens:
            usage
              ?.candidatesTokenCount ??
            0,

          finishReason:
            response.response
              .candidates?.[0]
              ?.finishReason ??
            null,

          cached: false,

          latencyMs:
            performance.now() -
            startedAt,
        };

      /**
       * Metrics
       */

      trackApiRequest(
        "GOOGLE",
        "completion",
        200,
        result.latencyMs
      );

      trackAiTokenUsage(
        "google",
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
          "Google Gemini completion generated",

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
          "Google Gemini completion failed",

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
    options: GoogleCompletionOptions = {}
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
    options: GoogleCompletionOptions = {}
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
          "Failed to parse Gemini JSON response",

        response,

        error,
      });

      throw new Error(
        "Invalid JSON response from Gemini"
      );
    }
  };

/* =========================================================
 * Streaming
 * ========================================================= */

export const streamCompletion =
  async (
    messages: GoogleMessage[],
    options: GoogleCompletionOptions = {}
  ) => {
    const model =
      getModel(
        options.model,
        options.systemInstruction
      );

    const prompt =
      messages
        .map(
          (
            message
          ) =>
            `${message.role}: ${sanitizePrompt(
              message.content
            )}`
        )
        .join("\n");

    return model.generateContentStream(
      {
        contents: [
          {
            role:
              "user",

            parts: [
              {
                text: prompt,
              },
            ],
          },
        ],

        generationConfig:
          {
            temperature:
              options.temperature ??
              TEMPERATURE,

            maxOutputTokens:
              options.maxTokens ??
              MAX_OUTPUT_TOKENS,
          },
      }
    );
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
  GEMINI_1_5_PRO:
    "gemini-1.5-pro",

  GEMINI_1_5_FLASH:
    "gemini-1.5-flash",

  GEMINI_2_0_FLASH:
    "gemini-2.0-flash",

  GEMINI_2_5_PRO:
    "gemini-2.5-pro-preview-05-06",
} as const;

/* =========================================================
 * Health Check
 * ========================================================= */

export const checkGoogleHealth =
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
  googleAI,

  MODELS,

  createCompletion,

  generateText,

  generateJson,

  streamCompletion,

  estimateTokens,

  checkGoogleHealth,
};