import process from "node:process";
import path from "node:path";

import { Client } from "pg";

import {
  acquireMigrationLock,
  ensureMigrationTable,
  getExecutedMigrations,
  loadMigrationFiles,
  log,
  releaseMigrationLock,
  rollbackMigration,
} from "./runner-utils";

interface RollbackConfig {
  databaseUrl: string;
  migrationsDirectory: string;
  target?: string;
  steps?: number;
  dryRun: boolean;
  governanceMode: string;
  runtime: string;
}

const GOVERNANCE_MODE = "audit-safe";

const RUNTIME_MODE = "deterministic-orchestration";

const DEFAULT_MIGRATIONS_DIRECTORY = path.resolve(
  process.cwd(),
  "database/migrations",
);

function parseConfig(): RollbackConfig {
  const databaseUrl = process.env.DATABASE_URL;

  if (!databaseUrl) {
    throw new Error("DATABASE_URL environment variable is required");
  }

  const targetArg = process.argv.find((arg) =>
    arg.startsWith("--target="),
  );

  const stepsArg = process.argv.find((arg) =>
    arg.startsWith("--steps="),
  );

  const dryRun = process.argv.includes("--dry-run");

  const migrationsDirectory =
    process.env.MIGRATIONS_DIRECTORY ??
    DEFAULT_MIGRATIONS_DIRECTORY;

  const target = targetArg?.split("=")[1];

  const steps = stepsArg
    ? Number.parseInt(stepsArg.split("=")[1], 10)
    : undefined;

  if (steps !== undefined && Number.isNaN(steps)) {
    throw new Error("Invalid --steps argument");
  }

  return {
    databaseUrl,
    migrationsDirectory,
    target,
    steps,
    dryRun,
    governanceMode: GOVERNANCE_MODE,
    runtime: RUNTIME_MODE,
  };
}

function resolveRollbackTargets(
  migrationIds: string[],
  target?: string,
  steps?: number,
): string[] {
  const reversed = [...migrationIds].reverse();

  if (target) {
    return reversed.filter(
      (migrationId) => migrationId >= target,
    );
  }

  if (steps !== undefined) {
    return reversed.slice(0, steps);
  }

  return reversed;
}

async function executeRollback(): Promise<void> {
  const config = parseConfig();

  log("INFO", "Initializing rollback runner", {
    governanceMode: config.governanceMode,
    runtime: config.runtime,
    migrationsDirectory: config.migrationsDirectory,
    target: config.target ?? null,
    steps: config.steps ?? null,
    dryRun: config.dryRun,
  });

  const client = new Client({
    connectionString: config.databaseUrl,
  });

  await client.connect();

  try {
    await acquireMigrationLock(client);

    await ensureMigrationTable(client);

    const migrationFiles = loadMigrationFiles(
      config.migrationsDirectory,
    );

    const executedMigrations =
      await getExecutedMigrations(client);

    const executedIds = migrationFiles
      .filter((migration) =>
        executedMigrations.has(migration.id),
      )
      .map((migration) => migration.id);

    if (executedIds.length === 0) {
      log("INFO", "No executed migrations detected");

      return;
    }

    const rollbackTargets = resolveRollbackTargets(
      executedIds,
      config.target,
      config.steps,
    );

    if (rollbackTargets.length === 0) {
      log("WARN", "No rollback targets resolved");

      return;
    }

    const rollbackMigrations = migrationFiles
      .filter((migration) =>
        rollbackTargets.includes(migration.id),
      )
      .sort((a, b) => b.id.localeCompare(a.id));

    log("INFO", "Resolved rollback migrations", {
      total: rollbackMigrations.length,
      migrations: rollbackMigrations.map(
        (migration) => migration.filename,
      ),
    });

    for (const migration of rollbackMigrations) {
      await rollbackMigration(client, migration, {
        migrationsDirectory: config.migrationsDirectory,
        databaseUrl: config.databaseUrl,
        governanceMode: config.governanceMode,
        runtime: config.runtime,
        dryRun: config.dryRun,
        direction: "down",
      });
    }

    log("INFO", "Rollback execution completed", {
      totalRolledBack: rollbackMigrations.length,
    });
  } catch (error) {
    log("ERROR", "Rollback execution failed", {
      error:
        error instanceof Error
          ? error.message
          : "Unknown error",
    });

    throw error;
  } finally {
    await releaseMigrationLock(client);

    await client.end();
  }
}

executeRollback().catch((error) => {
  log("ERROR", "Rollback runner terminated", {
    error:
      error instanceof Error
        ? error.message
        : "Unknown error",
  });

  process.exit(1);
});