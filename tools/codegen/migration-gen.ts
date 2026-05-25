import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import process from "node:process";

interface ColumnDefinition {
  name: string;
  type: string;
  nullable?: boolean;
  primaryKey?: boolean;
  unique?: boolean;
  default?: string;
  references?: {
    table: string;
    column: string;
    onDelete?: string;
    onUpdate?: string;
  };
}

interface IndexDefinition {
  name: string;
  columns: string[];
  unique?: boolean;
}

interface TableDefinition {
  tableName: string;
  schema?: string;
  columns: ColumnDefinition[];
  indexes?: IndexDefinition[];
}

interface GeneratorConfig {
  migrationsDirectory: string;
  governanceMode: string;
  runtime: string;
  dryRun: boolean;
}

const GOVERNANCE_MODE = "audit-safe";

const RUNTIME_MODE = "deterministic-orchestration";

const DEFAULT_MIGRATIONS_DIRECTORY = path.resolve(
  process.cwd(),
  "database/migrations",
);

function log(
  level: "INFO" | "WARN" | "ERROR",
  message: string,
  metadata?: Record<string, unknown>,
): void {
  const payload = {
    timestamp: new Date().toISOString(),
    level,
    platform: "autocto",
    runtime: RUNTIME_MODE,
    governance: GOVERNANCE_MODE,
    message,
    metadata: metadata ?? {},
  };

  process.stdout.write(`${JSON.stringify(payload)}\n`);
}

function getConfig(): GeneratorConfig {
  return {
    migrationsDirectory:
      process.env.MIGRATIONS_DIRECTORY ??
      DEFAULT_MIGRATIONS_DIRECTORY,
    governanceMode: GOVERNANCE_MODE,
    runtime: RUNTIME_MODE,
    dryRun: process.argv.includes("--dry-run"),
  };
}

function resolveInputPath(): string {
  const inputArg = process.argv.find((arg) =>
    arg.startsWith("--input="),
  );

  if (!inputArg) {
    throw new Error(
      "Missing required argument: --input=<schema.json>",
    );
  }

  const inputPath = inputArg.split("=")[1];

  if (!fs.existsSync(inputPath)) {
    throw new Error(
      `Schema definition file does not exist: ${inputPath}`,
    );
  }

  return path.resolve(inputPath);
}

function resolveMigrationName(): string {
  const nameArg = process.argv.find((arg) =>
    arg.startsWith("--name="),
  );

  if (!nameArg) {
    throw new Error(
      "Missing required argument: --name=<migration-name>",
    );
  }

  const value = nameArg.split("=")[1];

  return value
    .trim()
    .toLowerCase()
    .replace(/\s+/g, "_")
    .replace(/[^a-z0-9_]/g, "");
}

function loadTableDefinition(
  filePath: string,
): TableDefinition {
  const raw = fs.readFileSync(filePath, "utf8");

  const parsed = JSON.parse(raw) as TableDefinition;

  if (!parsed.tableName) {
    throw new Error(
      "Invalid schema definition: tableName missing",
    );
  }

  if (!parsed.columns || parsed.columns.length === 0) {
    throw new Error(
      "Invalid schema definition: columns missing",
    );
  }

  return parsed;
}

function buildColumnSql(
  column: ColumnDefinition,
): string {
  const statements: string[] = [];

  statements.push(`"${column.name}" ${column.type}`);

  if (column.primaryKey) {
    statements.push("PRIMARY KEY");
  }

  if (column.unique) {
    statements.push("UNIQUE");
  }

  if (column.nullable === false) {
    statements.push("NOT NULL");
  }

  if (column.default) {
    statements.push(`DEFAULT ${column.default}`);
  }

  if (column.references) {
    statements.push(
      `REFERENCES "${column.references.table}"("${column.references.column}")`,
    );

    if (column.references.onDelete) {
      statements.push(
        `ON DELETE ${column.references.onDelete}`,
      );
    }

    if (column.references.onUpdate) {
      statements.push(
        `ON UPDATE ${column.references.onUpdate}`,
      );
    }
  }

  return statements.join(" ");
}

function buildCreateTableSql(
  definition: TableDefinition,
): string {
  const schema = definition.schema ?? "public";

  const columns = definition.columns
    .map((column) => `  ${buildColumnSql(column)}`)
    .join(",\n");

  const indexes =
    definition.indexes
      ?.map((index) => {
        const uniqueness = index.unique
          ? "UNIQUE "
          : "";

        const indexColumns = index.columns
          .map((column) => `"${column}"`)
          .join(", ");

        return `
CREATE ${uniqueness}INDEX IF NOT EXISTS "${index.name}"
ON "${schema}"."${definition.tableName}" (${indexColumns});
`;
      })
      .join("\n") ?? "";

  return `
-- ============================================================================
-- AUTOCTO GENERATED MIGRATION
-- ============================================================================
-- Runtime: deterministic-orchestration
-- Governance: audit-safe
-- Generated At: ${new Date().toISOString()}
-- ============================================================================

CREATE SCHEMA IF NOT EXISTS "${schema}";

CREATE TABLE IF NOT EXISTS "${schema}"."${definition.tableName}" (
${columns}
);

${indexes}
`;
}

function buildDropTableSql(
  definition: TableDefinition,
): string {
  const schema = definition.schema ?? "public";

  return `
-- ============================================================================
-- AUTOCTO GENERATED ROLLBACK
-- ============================================================================
-- Runtime: deterministic-orchestration
-- Governance: audit-safe
-- ============================================================================

DROP TABLE IF EXISTS "${schema}"."${definition.tableName}" CASCADE;
`;
}

function generateTimestamp(): string {
  const now = new Date();

  const parts = [
    now.getUTCFullYear(),
    String(now.getUTCMonth() + 1).padStart(2, "0"),
    String(now.getUTCDate()).padStart(2, "0"),
    String(now.getUTCHours()).padStart(2, "0"),
    String(now.getUTCMinutes()).padStart(2, "0"),
    String(now.getUTCSeconds()).padStart(2, "0"),
  ];

  return parts.join("");
}

function computeChecksum(content: string): string {
  return crypto
    .createHash("sha256")
    .update(content)
    .digest("hex");
}

function ensureDirectory(directory: string): void {
  fs.mkdirSync(directory, {
    recursive: true,
  });
}

function writeMigrationFiles(
  config: GeneratorConfig,
  migrationName: string,
  upSql: string,
  downSql: string,
): void {
  ensureDirectory(config.migrationsDirectory);

  const timestamp = generateTimestamp();

  const baseName = `${timestamp}_${migrationName}`;

  const upFile = path.join(
    config.migrationsDirectory,
    `${baseName}.up.sql`,
  );

  const downFile = path.join(
    config.migrationsDirectory,
    `${baseName}.down.sql`,
  );

  const metadataFile = path.join(
    config.migrationsDirectory,
    `${baseName}.metadata.json`,
  );

  const metadata = {
    migration: baseName,
    generatedAt: new Date().toISOString(),
    governanceMode: config.governanceMode,
    runtime: config.runtime,
    checksums: {
      up: computeChecksum(upSql),
      down: computeChecksum(downSql),
    },
  };

  if (config.dryRun) {
    log("INFO", "Dry-run enabled, skipping file writes", {
      upFile,
      downFile,
      metadataFile,
    });

    return;
  }

  fs.writeFileSync(upFile, upSql.trimStart(), "utf8");

  fs.writeFileSync(downFile, downSql.trimStart(), "utf8");

  fs.writeFileSync(
    metadataFile,
    JSON.stringify(metadata, null, 2),
    "utf8",
  );

  log("INFO", "Migration files generated", {
    upFile,
    downFile,
    metadataFile,
  });
}

async function run(): Promise<void> {
  const config = getConfig();

  const inputPath = resolveInputPath();

  const migrationName = resolveMigrationName();

  log("INFO", "Starting migration generation", {
    inputPath,
    migrationName,
    migrationsDirectory:
      config.migrationsDirectory,
    governanceMode: config.governanceMode,
    runtime: config.runtime,
    dryRun: config.dryRun,
  });

  const definition = loadTableDefinition(
    inputPath,
  );

  const upSql = buildCreateTableSql(
    definition,
  );

  const downSql = buildDropTableSql(
    definition,
  );

  writeMigrationFiles(
    config,
    migrationName,
    upSql,
    downSql,
  );

  log("INFO", "Migration generation completed", {
    tableName: definition.tableName,
    schema: definition.schema ?? "public",
  });
}

run().catch((error) => {
  log("ERROR", "Migration generation failed", {
    error:
      error instanceof Error
        ? error.message
        : "Unknown error",
  });

  process.exit(1);
});