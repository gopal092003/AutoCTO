/* =========================================================
 * AutoCTO Prompt Loader
 * ========================================================= */

import fs from "node:fs/promises";

import path from "node:path";

import {
  nanoid,
} from "nanoid";

import {
  logger,
} from "@autocto/logger";

import {
  registerTemplate,
  type PromptTemplate,
} from "./engine";

/* =========================================================
 * Types
 * ========================================================= */

export interface LoadPromptOptions {
  recursive?: boolean;

  extensions?: string[];

  ignoreInvalid?: boolean;
}

export interface PromptFile {
  id?: string;

  name: string;

  description?: string;

  version?: string;

  tags?: string[];

  content: string;
}

export interface LoadedPromptResult {
  loaded: number;

  failed: number;

  templates: PromptTemplate[];

  errors: Array<{
    file: string;

    error: string;
  }>;
}

/* =========================================================
 * Constants
 * ========================================================= */

const DEFAULT_EXTENSIONS =
  [
    ".prompt",

    ".txt",

    ".md",

    ".hbs",
  ];

/* =========================================================
 * Helpers
 * ========================================================= */

const normalizePath = (
  value: string
): string => {
  return path.resolve(
    value
  );
};

const isSupportedExtension =
  (
    filePath: string,
    extensions: string[]
  ): boolean => {
    return extensions.includes(
      path.extname(
        filePath
      )
    );
  };

const parseFrontmatter =
  (
    content: string
  ): {
    metadata: Partial<PromptFile>;

    body: string;
  } => {
    const frontmatterRegex =
      /^---\n([\s\S]*?)\n---\n?/;

    const match =
      content.match(
        frontmatterRegex
      );

    if (!match) {
      return {
        metadata: {},

        body: content,
      };
    }

    const metadataBlock =
      match[1];

    const body =
      content.replace(
        frontmatterRegex,
        ""
      );

    const metadata: Partial<PromptFile> =
      {};

    for (const line of metadataBlock.split(
      "\n"
    )) {
      const [
        key,
        ...rest
      ] = line.split(
        ":"
      );

      if (!key) {
        continue;
      }

      const value =
        rest
          .join(":")
          .trim();

      switch (
        key.trim()
      ) {
        case "name":
          metadata.name =
            value;
          break;

        case "description":
          metadata.description =
            value;
          break;

        case "version":
          metadata.version =
            value;
          break;

        case "tags":
          metadata.tags =
            value
              .split(",")
              .map(
                (
                  tag
                ) =>
                  tag.trim()
              );
          break;

        default:
          break;
      }
    }

    return {
      metadata,

      body,
    };
  };

const buildTemplateName =
  (
    filePath: string
  ): string => {
    return path
      .basename(
        filePath,
        path.extname(
          filePath
        )
      )
      .replace(
        /\s+/g,
        "-"
      )
      .toLowerCase();
  };

/* =========================================================
 * File Discovery
 * ========================================================= */

export const discoverPromptFiles =
  async (
    directory: string,
    options: LoadPromptOptions = {}
  ): Promise<string[]> => {
    const recursive =
      options.recursive ??
      true;

    const extensions =
      options.extensions ??
      DEFAULT_EXTENSIONS;

    const files: string[] =
      [];

    const walk =
      async (
        currentPath: string
      ) => {
        const entries =
          await fs.readdir(
            currentPath,
            {
              withFileTypes:
                true,
            }
          );

        for (const entry of entries) {
          const fullPath =
            path.join(
              currentPath,
              entry.name
            );

          if (
            entry.isDirectory()
          ) {
            if (
              recursive
            ) {
              await walk(
                fullPath
              );
            }

            continue;
          }

          if (
            isSupportedExtension(
              fullPath,
              extensions
            )
          ) {
            files.push(
              fullPath
            );
          }
        }
      };

    await walk(
      normalizePath(
        directory
      )
    );

    return files;
  };

/* =========================================================
 * Load Prompt File
 * ========================================================= */

export const loadPromptFile =
  async (
    filePath: string
  ): Promise<PromptTemplate> => {
    const absolutePath =
      normalizePath(
        filePath
      );

    const rawContent =
      await fs.readFile(
        absolutePath,
        "utf8"
      );

    const parsed =
      parseFrontmatter(
        rawContent
      );

    const template =
      registerTemplate(
        {
          id:
            parsed.metadata.id ??
            nanoid(),

          name:
            parsed.metadata
              .name ??
            buildTemplateName(
              absolutePath
            ),

          description:
            parsed.metadata
              .description,

          version:
            parsed.metadata
              .version ??
            "1.0.0",

          tags:
            parsed.metadata
              .tags ?? [],

          content:
            parsed.body.trim(),
        }
      );

    logger.info({
      message:
        "Prompt file loaded",

      file:
        absolutePath,

      templateId:
        template.id,

      name:
        template.name,
    });

    return template;
  };

/* =========================================================
 * Load Prompt Directory
 * ========================================================= */

export const loadPromptDirectory =
  async (
    directory: string,
    options: LoadPromptOptions = {}
  ): Promise<LoadedPromptResult> => {
    const files =
      await discoverPromptFiles(
        directory,
        options
      );

    const result: LoadedPromptResult =
      {
        loaded: 0,

        failed: 0,

        templates: [],

        errors: [],
      };

    for (const file of files) {
      try {
        const template =
          await loadPromptFile(
            file
          );

        result.templates.push(
          template
        );

        result.loaded++;
      } catch (error) {
        result.failed++;

        result.errors.push(
          {
            file,

            error:
              error instanceof
              Error
                ? error.message
                : "Unknown error",
          }
        );

        logger.error({
          message:
            "Failed to load prompt file",

          file,

          error,
        });

        if (
          !options.ignoreInvalid
        ) {
          throw error;
        }
      }
    }

    logger.info({
      message:
        "Prompt directory loaded",

      directory,

      loaded:
        result.loaded,

      failed:
        result.failed,
    });

    return result;
  };

/* =========================================================
 * JSON Prompt Loader
 * ========================================================= */

export const loadPromptJson =
  async (
    filePath: string
  ): Promise<
    PromptTemplate[]
  > => {
    const absolutePath =
      normalizePath(
        filePath
      );

    const raw =
      await fs.readFile(
        absolutePath,
        "utf8"
      );

    const parsed =
      JSON.parse(
        raw
      ) as PromptFile[];

    const templates: PromptTemplate[] =
      [];

    for (const item of parsed) {
      const template =
        registerTemplate(
          {
            id:
              item.id,

            name:
              item.name,

            description:
              item.description,

            version:
              item.version ??
              "1.0.0",

            tags:
              item.tags ??
              [],

            content:
              item.content,
          }
        );

      templates.push(
        template
      );
    }

    logger.info({
      message:
        "JSON prompt file loaded",

      file:
        absolutePath,

      count:
        templates.length,
    });

    return templates;
  };

/* =========================================================
 * Export Templates
 * ========================================================= */

export const exportTemplates =
  async (
    filePath: string,
    templates: PromptTemplate[]
  ): Promise<void> => {
    const absolutePath =
      normalizePath(
        filePath
      );

    await fs.writeFile(
      absolutePath,
      JSON.stringify(
        templates,
        null,
        2
      ),
      "utf8"
    );

    logger.info({
      message:
        "Prompt templates exported",

      file:
        absolutePath,

      count:
        templates.length,
    });
  };

/* =========================================================
 * Hot Reload
 * ========================================================= */

export const watchPromptDirectory =
  (
    directory: string,
    callback?: (
      template: PromptTemplate
    ) => void
  ): void => {
    const absolutePath =
      normalizePath(
        directory
      );

    fs.watch(
      absolutePath,
      {
        recursive: true,
      },
      async (
        eventType,
        filename
      ) => {
        if (
          !filename
        ) {
          return;
        }

        const fullPath =
          path.join(
            absolutePath,
            filename
          );

        try {
          const template =
            await loadPromptFile(
              fullPath
            );

          logger.info({
            message:
              "Prompt file reloaded",

            file:
              fullPath,

            eventType,
          });

          callback?.(
            template
          );
        } catch (error) {
          logger.error({
            message:
              "Prompt hot reload failed",

            file:
              fullPath,

            error,
          });
        }
      }
    );

    logger.info({
      message:
        "Watching prompt directory",

      directory:
        absolutePath,
    });
  };

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  discoverPromptFiles,

  loadPromptFile,

  loadPromptDirectory,

  loadPromptJson,

  exportTemplates,

  watchPromptDirectory,
};