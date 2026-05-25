import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import process from "node:process";

import { Client } from "pg";

type MigrationDirection = "up" | "down";

interface MigrationFile {
  id: string;
  checksum: string;
  filePath: string;
  filename: string;
  sql: string;
}

interface MigrationRecord {
  id: string;
  checksum: string;
  executed_at: string;
}

interface RunnerConfig {
  migrationsDirectory: string;
  databaseUrl: string;
  governanceMode: string;
  runtime: string;
  dryRun: boolean;
  direction: MigrationDirection;
  target?: string;
}

const DEFAULT_MIGRATIONS_DIRECTORY =
  path.resolve(process.cwd(), "database/migrations");

const GOVERNANCE_MODE = "audit-safe";

const RUNTIME_MODE = "deterministic-orchestration";

const MIGRATION_TABLE = "platform_schema_migrations";

const LOCK_KEY = 842113991;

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

function getConfig(): RunnerConfig {
  const directionArg = process.argv.find((arg) =>
    arg.startsWith("--direction="),
  );

  const targetArg = process.argv.find((arg) =>
    arg.startsWith("--target="),
  );

  const dryRun = process.argv.includes("--dry-run");

  const migrationsDirectory =
    process.env.MIGRATIONS_DIRECTORY ??
    DEFAULT_MIGRATIONS_DIRECTORY;

  const databaseUrl = process.env.DATABASE_URL;

  if (!databaseUrl) {
    throw new Error("DATABASE_URL environment variable is required");
  }

  const direction = (
    directionArg?.split("=")[1] ?? "up"
  ) as MigrationDirection;

  return {
    migrationsDirectory,
    databaseUrl,
    governanceMode: GOVERNANCE_MODE,
    runtime: RUNTIME_MODE,
    dryRun,
    direction,
    target: targetArg?.split("=")[1],
  };
}

function computeChecksum(content: string): string {
  return crypto
    .createHash("sha256")
    .update(content)
    .digest("hex");
}

function loadMigrationFiles(
  migrationsDirectory: string,
): MigrationFile[] {
  if (!fs.existsSync(migrationsDirectory)) {
    throw new Error(
      `Migrations directory does not exist: ${migrationsDirectory}`,
    );
  }

  const files = fs
    .readdirSync(migrationsDirectory)
    .filter((file) => file.endsWith(".sql"))
    .sort();

  return files.map((filename) => {
    const filePath = path.join(migrationsDirectory, filename);

    const sql = fs.readFileSync(filePath, "utf8");

    return {
      id: filename.replace(".sql", ""),
      checksum: computeChecksum(sql),
      filePath,
      filename,
      sql,
    };
  });
}

async function ensureMigrationTable(client: Client): Promise<void> {
  const query = `
    CREATE TABLE IF NOT EXISTS ${MIGRATION_TABLE} (
      id TEXT PRIMARY KEY,
      checksum TEXT NOT NULL,
      executed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
      governance_mode TEXT NOT NULL,
      runtime_mode TEXT NOT NULL
    );
  `;

  await client.query(query);
}

async function acquireMigrationLock(
  client: Client,
): Promise<void> {
  await client.query(
    `SELECT pg_advisory_lock(${LOCK_KEY});`,
  );
}

async function releaseMigrationLock(
  client: Client,
): Promise<void> {
  await client.query(
    `SELECT pg_advisory_unlock(${LOCK_KEY});`,
  );
}

async function getExecutedMigrations(
  client: Client,
): Promise<Map<string, MigrationRecord>> {
  const result = await client.query<MigrationRecord>(
    `
      SELECT
        id,
        checksum,
        executed_at
      FROM ${MIGRATION_TABLE}
      ORDER BY executed_at ASC;
    `,
  );

  return new Map(
    result.rows.map((row) => [row.id, row]),
  );
}

async function validateChecksums(
  executed: Map<string, MigrationRecord>,
  files: MigrationFile[],
): Promise<void> {
  for (const file of files) {
    const existing = executed.get(file.id);

    if (!existing) {
      continue;
    }

    if (existing.checksum !== file.checksum) {
      throw new Error(
        `Checksum mismatch detected for migration: ${file.filename}`,
      );
    }
  }
}

async function executeMigration(
  client: Client,
  migration: MigrationFile,
  config: RunnerConfig,
): Promise<void> {
  log("INFO", "Executing migration", {
    migration: migration.filename,
    direction: config.direction,
  });

  if (config.dryRun) {
    log("INFO", "Dry-run enabled, skipping execution", {
      migration: migration.filename,
    });

    return;
  }

  await client.query("BEGIN");

  try {
    await client.query(migration.sql);

    await client.query(
      `
        INSERT INTO ${MIGRATION_TABLE} (
          id,
          checksum,
          governance_mode,
          runtime_mode
        )
        VALUES ($1, $2, $3, $4)
        ON CONFLICT (id)
        DO NOTHING;
      `,
      [
        migration.id,
        migration.checksum,
        config.governanceMode,
        config.runtime,
      ],
    );

    await client.query("COMMIT");

    log("INFO", "Migration completed", {
      migration: migration.filename,
    });
  } catch (error) {
    await client.query("ROLLBACK");

    log("ERROR", "Migration execution failed", {
      migration: migration.filename,
      error:
        error instanceof Error
          ? error.message
          : "Unknown error",
    });

    throw error;
  }
}

async function rollbackMigration(
  client: Client,
  migration: MigrationFile,
  config: RunnerConfig,
): Promise<void> {
  log("WARN", "Rolling back migration", {
    migration: migration.filename,
  });

  if (config.dryRun) {
    log("INFO", "Dry-run enabled, rollback skipped", {
      migration: migration.filename,
    });

    return;
  }

  await client.query("BEGIN");

  try {
    await client.query(migration.sql);

    await client.query(
      `
        DELETE FROM ${MIGRATION_TABLE}
        WHERE id = $1;
      `,
      [migration.id],
    );

    await client.query("COMMIT");

    log("INFO", "Rollback completed", {
      migration: migration.filename,
    });
  } catch (error) {
    await client.query("ROLLBACK");

    log("ERROR", "Rollback failed", {
      migration: migration.filename,
      error:
        error instanceof Error
          ? error.message
          : "Unknown error",
    });

    throw error;
  }
}

function resolvePendingMigrations(
  files: MigrationFile[],
  executed: Map<string, MigrationRecord>,
  target?: string,
): MigrationFile[] {
  const pending = files.filter(
    (migration) => !executed.has(migration.id),
  );

  if (!target) {
    return pending;
  }

  return pending.filter(
    (migration) => migration.id <= target,
  );
}

function resolveRollbackMigrations(
  files: MigrationFile[],
  executed: Map<string, MigrationRecord>,
  target?: string,
): MigrationFile[] {
  const executedMigrations = files.filter((migration) =>
    executed.has(migration.id),
  );

  const reversed = [...executedMigrations].reverse();

  if (!target) {
    return reversed;
  }

  return reversed.filter(
    (migration) => migration.id >= target,
  );
}

async function run(): Promise<void> {
  const config = getConfig();

  log("INFO", "Starting migration runner", {
    migrationsDirectory: config.migrationsDirectory,
    governanceMode: config.governanceMode,
    runtime: config.runtime,
    direction: config.direction,
    dryRun: config.dryRun,
    target: config.target ?? null,
  });

  const migrations = loadMigrationFiles(
    config.migrationsDirectory,
  );

  const client = new Client({
    connectionString: config.databaseUrl,
  });

  await client.connect();

  try {
    await acquireMigrationLock(client);

    await ensureMigrationTable(client);

    const executed = await getExecutedMigrations(client);

    await validateChecksums(executed, migrations);

    if (config.direction === "up") {
      const pending = resolvePendingMigrations(
        migrations,
        executed,
        config.target,
      );

      if (pending.length === 0) {
        log("INFO", "No pending migrations detected");

        return;
      }

      for (const migration of pending) {
        await executeMigration(
          client,
          migration,
          config,
        );
      }
    } else {
      const rollbackTargets = resolveRollbackMigrations(
        migrations,
        executed,
        config.target,
      );

      if (rollbackTargets.length === 0) {
        log("INFO", "No rollback migrations detected");

        return;
      }

      for (const migration of rollbackTargets) {
        await rollbackMigration(
          client,
          migration,
          config,
        );
      }
    }

    log("INFO", "Migration runner completed successfully");
  } finally {
    await releaseMigrationLock(client);

    await client.end();
  }
}

run().catch((error) => {
  log("ERROR", "Migration runner terminated", {
    error:
      error instanceof Error
        ? error.message
        : "Unknown error",
  });

  process.exit(1);
});