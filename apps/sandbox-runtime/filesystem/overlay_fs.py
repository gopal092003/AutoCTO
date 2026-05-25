from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import logging
import shutil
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
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# OVERLAY FILESYSTEM CONFIG
=====================================================


@dataclass(slots=True)
class OverlayFilesystemConfig:
    lowerdir: str
    upperdir_root: str
    workdir_root: str
    merged_root: str
    cleanup_on_destroy: bool
    readonly_lowerdir: bool
    max_overlay_size_mb: int

    def serialize_config(
        self,
    ) -> dict[str, Any]:
        return {
            "lowerdir": (
                self.lowerdir
            ),
            "upperdir_root": (
                self.upperdir_root
            ),
            "workdir_root": (
                self.workdir_root
            ),
            "merged_root": (
                self.merged_root
            ),
            "cleanup_on_destroy": (
                self.cleanup_on_destroy
            ),
            "readonly_lowerdir": (
                self.readonly_lowerdir
            ),
            "max_overlay_size_mb": (
                self.max_overlay_size_mb
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return (
            self.serialize_config()
        )


=====================================================
# OVERLAY FILESYSTEM
=====================================================


@dataclass(slots=True)
class OverlayFilesystem:
    overlay_id: str
    lowerdir: str
    upperdir: str
    workdir: str
    mergeddir: str
    mounted: bool
    created_at: datetime

    def serialize_overlay(
        self,
    ) -> dict[str, Any]:
        return {
            "overlay_id": (
                self.overlay_id
            ),
            "lowerdir": (
                self.lowerdir
            ),
            "upperdir": (
                self.upperdir
            ),
            "workdir": (
                self.workdir
            ),
            "mergeddir": (
                self.mergeddir
            ),
            "mounted": (
                self.mounted
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "overlay_id": (
                self.overlay_id
            ),
            "mounted": (
                self.mounted
            ),
            "mergeddir": (
                self.mergeddir
            ),
        }


=====================================================
# OVERLAY CREATE REQUEST
=====================================================


@dataclass(slots=True)
class OverlayCreateRequest:
    workspace_name: str
    config: (
        OverlayFilesystemConfig
    )
    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "workspace_name": (
                self.workspace_name
            ),
            "config": (
                self.config.serialize_config()
            ),
            "metadata": (
                self.metadata or {}
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "workspace_name": (
                self.workspace_name
            ),
        }


=====================================================
# OVERLAY DESTROY RESULT
=====================================================


@dataclass(slots=True)
class OverlayDestroyResult:
    overlay_id: str
    destroyed: bool
    removed_directories: list[str]
    completed_at: datetime

    def serialize_result(
        self,
    ) -> dict[str, Any]:
        return {
            "overlay_id": (
                self.overlay_id
            ),
            "destroyed": (
                self.destroyed
            ),
            "removed_directories": (
                self.removed_directories
            ),
            "completed_at": (
                self.completed_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "overlay_id": (
                self.overlay_id
            ),
            "destroyed": (
                self.destroyed
            ),
            "removed_directory_count": len(
                self.removed_directories,
            ),
        }


=====================================================
# OVERLAY FILESYSTEM MANAGER
=====================================================


@dataclass(slots=True)
class OverlayFilesystemManager:
    active_overlays: dict[
        str,
        OverlayFilesystem
    ]

    async def create_overlay(
        self,
        request: OverlayCreateRequest,
    ) -> OverlayFilesystem:
        logger.info(
            "overlay_filesystem_creation_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        overlay_id = str(
            uuid.uuid4(),
        )

        upperdir = str(
            Path(
                request.config.upperdir_root,
            ) / overlay_id
        )

        workdir = str(
            Path(
                request.config.workdir_root,
            ) / overlay_id
        )

        mergeddir = str(
            Path(
                request.config.merged_root,
            ) / overlay_id
        )

        await self._create_directory(
            upperdir,
        )

        await self._create_directory(
            workdir,
        )

        await self._create_directory(
            mergeddir,
        )

        overlay = OverlayFilesystem(
            overlay_id=overlay_id,
            lowerdir=(
                request.config.lowerdir
            ),
            upperdir=upperdir,
            workdir=workdir,
            mergeddir=mergeddir,
            mounted=False,
            created_at=datetime.now(
                UTC,
            ),
        )

        await self._mount_overlay(
            overlay=overlay,
        )

        self.active_overlays[
            overlay_id
        ] = overlay

        logger.info(
            "overlay_filesystem_created",
            extra={
                "overlay": (
                    overlay.snapshot()
                ),
            },
        )

        return overlay

    async def destroy_overlay(
        self,
        overlay_id: str,
    ) -> OverlayDestroyResult:
        logger.info(
            "overlay_filesystem_destroy_started",
            extra={
                "overlay_id": (
                    overlay_id
                ),
            },
        )

        overlay = (
            self.active_overlays.get(
                overlay_id,
            )
        )

        if overlay is None:
            logger.warning(
                "overlay_not_found",
                extra={
                    "overlay_id": (
                        overlay_id
                    ),
                },
            )

            return (
                OverlayDestroyResult(
                    overlay_id=(
                        overlay_id
                    ),
                    destroyed=False,
                    removed_directories=[],
                    completed_at=(
                        datetime.now(
                            UTC,
                        )
                    ),
                )
            )

        removed_directories: list[
            str
        ] = []

        try:
            if overlay.mounted:
                await self._unmount_overlay(
                    overlay=overlay,
                )

            for directory in [
                overlay.upperdir,
                overlay.workdir,
                overlay.mergeddir,
            ]:
                await self._remove_directory(
                    directory,
                )

                removed_directories.append(
                    directory,
                )

            self.active_overlays.pop(
                overlay_id,
                None,
            )

            result = (
                OverlayDestroyResult(
                    overlay_id=(
                        overlay_id
                    ),
                    destroyed=True,
                    removed_directories=(
                        removed_directories
                    ),
                    completed_at=(
                        datetime.now(
                            UTC,
                        )
                    ),
                )
            )

            logger.info(
                "overlay_filesystem_destroy_completed",
                extra={
                    "result": (
                        result.snapshot()
                    ),
                },
            )

            return result

        except Exception:
            logger.exception(
                "overlay_filesystem_destroy_failed",
                extra={
                    "overlay_id": (
                        overlay_id
                    ),
                },
            )

            return (
                OverlayDestroyResult(
                    overlay_id=(
                        overlay_id
                    ),
                    destroyed=False,
                    removed_directories=(
                        removed_directories
                    ),
                    completed_at=(
                        datetime.now(
                            UTC,
                        )
                    ),
                )
            )

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "overlay_manager": (
                "overlay_filesystem_manager"
            ),
            "active_overlay_count": len(
                self.active_overlays,
            ),
            "active_overlays": [
                overlay.snapshot()
                for overlay in (
                    self.active_overlays.values()
                )
            ],
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    async def _mount_overlay(
        self,
        overlay: OverlayFilesystem,
    ) -> None:
        logger.info(
            "overlay_mount_started",
            extra={
                "overlay_id": (
                    overlay.overlay_id
                ),
            },
        )

        mount_command = [
            "mount",
            "-t",
            "overlay",
            "overlay",
            "-o",
            (
                f"lowerdir="
                f"{overlay.lowerdir},"
                f"upperdir="
                f"{overlay.upperdir},"
                f"workdir="
                f"{overlay.workdir}"
            ),
            overlay.mergeddir,
        ]

        process = (
            await asyncio.create_subprocess_exec(
                *mount_command,
                stdout=(
                    asyncio.subprocess.PIPE
                ),
                stderr=(
                    asyncio.subprocess.PIPE
                ),
            )
        )

        stdout, stderr = (
            await process.communicate()
        )

        if process.returncode != 0:
            logger.error(
                "overlay_mount_failed",
                extra={
                    "overlay_id": (
                        overlay.overlay_id
                    ),
                    "stderr": (
                        stderr.decode(
                            "utf-8",
                            errors="ignore",
                        )
                    ),
                },
            )

            raise RuntimeError(
                "overlay_mount_failed"
            )

        overlay.mounted = True

        logger.info(
            "overlay_mount_completed",
            extra={
                "overlay_id": (
                    overlay.overlay_id
                ),
            },
        )

    async def _unmount_overlay(
        self,
        overlay: OverlayFilesystem,
    ) -> None:
        logger.info(
            "overlay_unmount_started",
            extra={
                "overlay_id": (
                    overlay.overlay_id
                ),
            },
        )

        process = (
            await asyncio.create_subprocess_exec(
                "umount",
                overlay.mergeddir,
                stdout=(
                    asyncio.subprocess.PIPE
                ),
                stderr=(
                    asyncio.subprocess.PIPE
                ),
            )
        )

        stdout, stderr = (
            await process.communicate()
        )

        if process.returncode != 0:
            logger.error(
                "overlay_unmount_failed",
                extra={
                    "overlay_id": (
                        overlay.overlay_id
                    ),
                    "stderr": (
                        stderr.decode(
                            "utf-8",
                            errors="ignore",
                        )
                    ),
                },
            )

            raise RuntimeError(
                "overlay_unmount_failed"
            )

        overlay.mounted = False

        logger.info(
            "overlay_unmount_completed",
            extra={
                "overlay_id": (
                    overlay.overlay_id
                ),
            },
        )

    async def _create_directory(
        self,
        directory: str,
    ) -> None:
        path = Path(
            directory,
        )

        await asyncio.to_thread(
            path.mkdir,
            parents=True,
            exist_ok=True,
        )

    async def _remove_directory(
        self,
        directory: str,
    ) -> None:
        path = Path(
            directory,
        )

        if not path.exists():
            return

        await asyncio.to_thread(
            shutil.rmtree,
            path,
            True,
        )


=====================================================
# FACTORY
=====================================================


def create_overlay_filesystem_manager(
) -> OverlayFilesystemManager:
    return (
        OverlayFilesystemManager(
            active_overlays={},
        )
    )