from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import logging
import shutil
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import Any

=====================================================
# LOCAL IMPORTS
=====================================================

from domain.Sandbox import Sandbox
from domain.Sandbox import SandboxStatus

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# TEARDOWN REQUEST
=====================================================


@dataclass(slots=True)
class TeardownSandboxRequest:
    sandbox: Sandbox
    remove_workspace: bool = True
    force: bool = False
    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "sandbox_id": (
                self.sandbox.sandbox_id
            ),
            "remove_workspace": (
                self.remove_workspace
            ),
            "force": self.force,
            "metadata": (
                self.metadata or {}
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "sandbox_id": (
                self.sandbox.sandbox_id
            ),
            "status": (
                self.sandbox.status.value
            ),
            "remove_workspace": (
                self.remove_workspace
            ),
        }


=====================================================
# TEARDOWN RESULT
=====================================================


@dataclass(slots=True)
class TeardownSandboxResult:
    sandbox_id: str
    workspace_removed: bool
    sandbox_destroyed: bool
    completed_at: datetime

    def serialize_result(
        self,
    ) -> dict[str, Any]:
        return {
            "sandbox_id": (
                self.sandbox_id
            ),
            "workspace_removed": (
                self.workspace_removed
            ),
            "sandbox_destroyed": (
                self.sandbox_destroyed
            ),
            "completed_at": (
                self.completed_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "sandbox_id": (
                self.sandbox_id
            ),
            "workspace_removed": (
                self.workspace_removed
            ),
            "sandbox_destroyed": (
                self.sandbox_destroyed
            ),
        }


=====================================================
# SANDBOX TEARDOWN SERVICE
=====================================================


@dataclass(slots=True)
class SandboxTeardownService:
    async def teardown(
        self,
        request: TeardownSandboxRequest,
    ) -> TeardownSandboxResult:
        logger.info(
            "sandbox_teardown_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        sandbox = request.sandbox

        if (
            sandbox.status ==
            SandboxStatus.RUNNING
        ):
            logger.info(
                "sandbox_running_during_teardown",
                extra={
                    "sandbox_id": (
                        sandbox.sandbox_id
                    ),
                },
            )

            await sandbox.stop()

        workspace_removed = False

        if request.remove_workspace:
            workspace_removed = (
                await self._remove_workspace(
                    workspace_path=(
                        sandbox.workspace_path
                    ),
                    force=request.force,
                )
            )

        await sandbox.destroy()

        result = TeardownSandboxResult(
            sandbox_id=(
                sandbox.sandbox_id
            ),
            workspace_removed=(
                workspace_removed
            ),
            sandbox_destroyed=(
                sandbox.status ==
                SandboxStatus.DESTROYED
            ),
            completed_at=datetime.now(
                UTC,
            ),
        )

        logger.info(
            "sandbox_teardown_completed",
            extra={
                "result": (
                    result.snapshot()
                ),
            },
        )

        return result

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "service": (
                "sandbox_teardown_service"
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    async def _remove_workspace(
        self,
        workspace_path: str,
        force: bool,
    ) -> bool:
        logger.info(
            "sandbox_workspace_removal_started",
            extra={
                "workspace_path": (
                    workspace_path
                ),
                "force": force,
            },
        )

        path = Path(
            workspace_path,
        )

        if not path.exists():
            logger.warning(
                "sandbox_workspace_missing",
                extra={
                    "workspace_path": (
                        workspace_path
                    ),
                },
            )

            return False

        try:
            await asyncio.to_thread(
                shutil.rmtree,
                path,
                force,
            )

            logger.info(
                "sandbox_workspace_removed",
                extra={
                    "workspace_path": (
                        workspace_path
                    ),
                },
            )

            return True

        except Exception:
            logger.exception(
                "sandbox_workspace_removal_failed",
                extra={
                    "workspace_path": (
                        workspace_path
                    ),
                },
            )

            return False


=====================================================
# FACTORY
=====================================================


def create_sandbox_teardown_service(
) -> SandboxTeardownService:
    return SandboxTeardownService()