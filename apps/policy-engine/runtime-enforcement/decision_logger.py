from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import json
import logging
import uuid
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import Any

=====================================================
# THIRD PARTY IMPORTS
=====================================================

import aiofiles

=====================================================
# LOCAL IMPORTS
=====================================================

from runtime_enforcement.interceptor import (
    RuntimeInterceptionResult,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# DECISION LOG ENTRY
=====================================================


@dataclass(slots=True)
class DecisionLogEntry:
    log_id: str

    interception_id: str

    execution_id: str | None

    policy_path: str

    allowed: bool

    violations: list[str]

    warnings: list[str]

    metadata: dict[str, Any]

    logged_at: datetime

    def serialize_entry(
        self,
    ) -> dict[str, Any]:
        return {
            "log_id": self.log_id,
            "interception_id": (
                self.interception_id
            ),
            "execution_id": (
                self.execution_id
            ),
            "policy_path": (
                self.policy_path
            ),
            "allowed": (
                self.allowed
            ),
            "violations": (
                self.violations
            ),
            "warnings": (
                self.warnings
            ),
            "metadata": (
                self.metadata
            ),
            "logged_at": (
                self.logged_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "log_id": self.log_id,
            "policy_path": (
                self.policy_path
            ),
            "allowed": (
                self.allowed
            ),
            "violation_count": len(
                self.violations,
            ),
            "warning_count": len(
                self.warnings,
            ),
        }


=====================================================
# DECISION LOGGER
=====================================================


@dataclass(slots=True)
class PolicyDecisionLogger:
    log_directory: Path

    max_cached_entries: int = 1000

    async def log_decision(
        self,
        result: (
            RuntimeInterceptionResult
        ),
    ) -> DecisionLogEntry:
        logger.info(
            "policy_decision_logging_started",
            extra={
                "interception_id": (
                    result.interception_id
                ),
            },
        )

        await asyncio.to_thread(
            self.log_directory.mkdir,
            parents=True,
            exist_ok=True,
        )

        entry = DecisionLogEntry(
            log_id=str(
                uuid.uuid4(),
            ),
            interception_id=(
                result.interception_id
            ),
            execution_id=(
                result.execution_id
            ),
            policy_path=(
                result.policy_path
            ),
            allowed=(
                result.allowed
            ),
            violations=(
                result.violations
            ),
            warnings=(
                result.warnings
            ),
            metadata=(
                result.metadata
            ),
            logged_at=(
                datetime.now(
                    UTC,
                )
            ),
        )

        filename = (
            f"{entry.logged_at.strftime('%Y%m%d')}"
            f"_{entry.log_id}.json"
        )

        file_path = (
            self.log_directory
            / filename
        )

        serialized = json.dumps(
            entry.serialize_entry(),
            indent=2,
        )

        async with aiofiles.open(
            file_path,
            mode="w",
            encoding="utf-8",
        ) as file:
            await file.write(
                serialized,
            )

        logger.info(
            "policy_decision_logged",
            extra={
                "entry": (
                    entry.snapshot()
                ),
                "file_path": str(
                    file_path,
                ),
            },
        )

        return entry

    async def log_batch(
        self,
        results: list[
            RuntimeInterceptionResult
        ],
    ) -> list[DecisionLogEntry]:
        logger.info(
            "policy_decision_batch_logging_started",
            extra={
                "result_count": len(
                    results,
                ),
            },
        )

        entries = await asyncio.gather(
            *[
                self.log_decision(
                    result=result,
                )
                for result in (
                    results
                )
            ],
        )

        logger.info(
            "policy_decision_batch_logging_completed",
            extra={
                "entry_count": len(
                    entries,
                ),
            },
        )

        return entries

    async def list_recent_logs(
        self,
        limit: int = 50,
    ) -> list[str]:
        await asyncio.to_thread(
            self.log_directory.mkdir,
            parents=True,
            exist_ok=True,
        )

        files = await asyncio.to_thread(
            lambda: sorted(
                self.log_directory.glob(
                    "*.json",
                ),
                reverse=True,
            ),
        )

        return [
            str(file)
            for file in (
                files[:limit]
            )
        ]

    async def load_log(
        self,
        file_path: str,
    ) -> dict[str, Any]:
        async with aiofiles.open(
            file_path,
            mode="r",
            encoding="utf-8",
        ) as file:
            content = (
                await file.read()
            )

        return json.loads(
            content,
        )

    async def cleanup_old_logs(
        self,
        max_age_days: int = 30,
    ) -> int:
        logger.info(
            "policy_decision_cleanup_started",
            extra={
                "max_age_days": (
                    max_age_days
                ),
            },
        )

        deleted_count = 0

        files = await asyncio.to_thread(
            lambda: list(
                self.log_directory.glob(
                    "*.json",
                ),
            ),
        )

        now = datetime.now(
            UTC,
        )

        for file_path in files:
            stat = await asyncio.to_thread(
                file_path.stat,
            )

            modified_at = datetime.fromtimestamp(
                stat.st_mtime,
                tz=UTC,
            )

            age_days = (
                now - modified_at
            ).days

            if (
                age_days >
                max_age_days
            ):
                await asyncio.to_thread(
                    file_path.unlink,
                )

                deleted_count += 1

        logger.info(
            "policy_decision_cleanup_completed",
            extra={
                "deleted_count": (
                    deleted_count
                ),
            },
        )

        return deleted_count

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        recent_logs = (
            await self.list_recent_logs(
                limit=10,
            )
        )

        return {
            "service": (
                "policy_decision_logger"
            ),
            "log_directory": str(
                self.log_directory,
            ),
            "recent_log_count": len(
                recent_logs,
            ),
            "max_cached_entries": (
                self.max_cached_entries
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }


=====================================================
# FACTORY
=====================================================


def create_policy_decision_logger(
    log_directory: str = (
        "/tmp/autocto-policy-logs"
    ),
) -> PolicyDecisionLogger:
    return (
        PolicyDecisionLogger(
            log_directory=Path(
                log_directory,
            ),
        )
    )