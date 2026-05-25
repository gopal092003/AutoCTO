from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any

=====================================================
# LOCAL IMPORTS
=====================================================

from health.health_checker import (
    HealthCheckResult,
)
from health.health_checker import (
    HealthChecker,
)
from health.health_checker import (
    HealthStatus,
)
from health.health_checker import (
    create_health_check_target,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# MONITOR STATUS
=====================================================


class MonitorStatus(
    str,
    Enum,
):
    RUNNING = "running"

    STOPPED = "stopped"

    DEGRADED = "degraded"

    FAILED = "failed"


=====================================================
# MONITORED TARGET
=====================================================


@dataclass(slots=True)
class MonitoredTarget:
    target_name: str

    endpoint: str

    interval_seconds: int

    expected_status_code: int

    timeout_seconds: int

    headers: dict[str, str]

    metadata: dict[str, Any]

    enabled: bool = True

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "target_name": (
                self.target_name
            ),
            "endpoint": (
                self.endpoint
            ),
            "interval_seconds": (
                self.interval_seconds
            ),
            "expected_status_code": (
                self.expected_status_code
            ),
            "timeout_seconds": (
                self.timeout_seconds
            ),
            "headers": (
                self.headers
            ),
            "metadata": (
                self.metadata
            ),
            "enabled": (
                self.enabled
            ),
        }


=====================================================
# UPTIME SUMMARY
=====================================================


@dataclass(slots=True)
class UptimeSummary:
    target_name: str

    total_checks: int

    successful_checks: int

    failed_checks: int

    uptime_percentage: float

    average_response_time_ms: (
        float
    )

    latest_status: str

    latest_checked_at: datetime

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "target_name": (
                self.target_name
            ),
            "total_checks": (
                self.total_checks
            ),
            "successful_checks": (
                self.successful_checks
            ),
            "failed_checks": (
                self.failed_checks
            ),
            "uptime_percentage": (
                self.uptime_percentage
            ),
            "average_response_time_ms": (
                self.average_response_time_ms
            ),
            "latest_status": (
                self.latest_status
            ),
            "latest_checked_at": (
                self.latest_checked_at.isoformat()
            ),
        }


=====================================================
# UPTIME MONITOR
=====================================================


@dataclass(slots=True)
class UptimeMonitor:
    health_checker: HealthChecker

    monitor_status: MonitorStatus = (
        MonitorStatus.STOPPED
    )

    monitoring_tasks: dict[
        str,
        asyncio.Task[Any]
    ] | None = None

    health_history: dict[
        str,
        list[HealthCheckResult]
    ] | None = None

    started_at: datetime | None = None

    def __post_init__(
        self,
    ) -> None:
        if (
            self.monitoring_tasks
            is None
        ):
            self.monitoring_tasks = {}

        if (
            self.health_history
            is None
        ):
            self.health_history = {}

    =================================================
    # MONITOR OPERATIONS
    =================================================

    async def start_monitoring(
        self,
        targets: list[
            MonitoredTarget
        ],
    ) -> None:
        logger.info(
            "uptime_monitor_started",
            extra={
                "target_count": len(
                    targets,
                ),
            },
        )

        self.monitor_status = (
            MonitorStatus.RUNNING
        )

        self.started_at = (
            datetime.now(
                UTC,
            )
        )

        for target in targets:
            if not target.enabled:
                continue

            monitoring_task = (
                asyncio.create_task(
                    self._monitor_target(
                        target,
                    )
                )
            )

            self.monitoring_tasks[
                target.target_name
            ] = monitoring_task

            self.health_history[
                target.target_name
            ] = []

    async def stop_monitoring(
        self,
    ) -> None:
        logger.info(
            "uptime_monitor_stopping",
        )

        self.monitor_status = (
            MonitorStatus.STOPPED
        )

        for (
            target_name,
            task,
        ) in (
            self.monitoring_tasks.items()
        ):
            task.cancel()

            logger.info(
                "uptime_monitor_task_cancelled",
                extra={
                    "target_name": (
                        target_name
                    ),
                },
            )

        self.monitoring_tasks.clear()

    async def monitor_once(
        self,
        target: (
            MonitoredTarget
        ),
    ) -> HealthCheckResult:
        health_target = (
            create_health_check_target(
                target_name=(
                    target.target_name
                ),
                endpoint=(
                    target.endpoint
                ),
                expected_status_code=(
                    target.expected_status_code
                ),
                timeout_seconds=(
                    target.timeout_seconds
                ),
                headers=(
                    target.headers
                ),
                metadata=(
                    target.metadata
                ),
            )
        )

        result = (
            await self.health_checker.check_target(
                health_target,
            )
        )

        history = (
            self.health_history.setdefault(
                target.target_name,
                [],
            )
        )

        history.append(
            result,
        )

        if len(history) > 1000:
            del history[:-1000]

        return result

    async def uptime_summary(
        self,
        target_name: str,
    ) -> UptimeSummary:
        history = (
            self.health_history.get(
                target_name,
                [],
            )
        )

        if not history:
            return UptimeSummary(
                target_name=(
                    target_name
                ),
                total_checks=0,
                successful_checks=0,
                failed_checks=0,
                uptime_percentage=0.0,
                average_response_time_ms=0.0,
                latest_status=(
                    HealthStatus.UNKNOWN.value
                ),
                latest_checked_at=(
                    datetime.now(
                        UTC,
                    )
                ),
            )

        successful_checks = len(
            [
                result
                for result in (
                    history
                )
                if (
                    result.status
                    in {
                        HealthStatus.HEALTHY,
                        HealthStatus.DEGRADED,
                    }
                )
            ]
        )

        failed_checks = (
            len(history)
            - successful_checks
        )

        uptime_percentage = round(
            (
                successful_checks
                / len(history)
            )
            * 100,
            2,
        )

        average_response_time_ms = (
            round(
                sum(
                    result.response_time_ms
                    for result in (
                        history
                    )
                )
                / len(history),
                2,
            )
        )

        latest_result = history[-1]

        return UptimeSummary(
            target_name=(
                target_name
            ),
            total_checks=len(
                history,
            ),
            successful_checks=(
                successful_checks
            ),
            failed_checks=(
                failed_checks
            ),
            uptime_percentage=(
                uptime_percentage
            ),
            average_response_time_ms=(
                average_response_time_ms
            ),
            latest_status=(
                latest_result.status.value
            ),
            latest_checked_at=(
                latest_result.checked_at
            ),
        )

    async def all_summaries(
        self,
    ) -> list[UptimeSummary]:
        summaries = []

        for target_name in (
            self.health_history.keys()
        ):
            summary = (
                await self.uptime_summary(
                    target_name,
                )
            )

            summaries.append(
                summary,
            )

        return summaries

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        summaries = (
            await self.all_summaries()
        )

        return {
            "service": (
                "uptime_monitor"
            ),
            "monitor_status": (
                self.monitor_status.value
            ),
            "started_at": (
                self.started_at.isoformat()
                if self.started_at
                else None
            ),
            "active_monitors": list(
                self.monitoring_tasks.keys()
            ),
            "summaries": [
                summary.serialize()
                for summary in (
                    summaries
                )
            ],
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    =================================================
    # INTERNAL OPERATIONS
    =================================================

    async def _monitor_target(
        self,
        target: (
            MonitoredTarget
        ),
    ) -> None:
        logger.info(
            "target_monitor_started",
            extra={
                "target_name": (
                    target.target_name
                ),
            },
        )

        while (
            self.monitor_status
            == MonitorStatus.RUNNING
        ):
            try:
                result = (
                    await self.monitor_once(
                        target,
                    )
                )

                logger.info(
                    "target_monitor_health_result",
                    extra={
                        "target_name": (
                            target.target_name
                        ),
                        "status": (
                            result.status.value
                        ),
                    },
                )

            except asyncio.CancelledError:
                logger.info(
                    "target_monitor_cancelled",
                    extra={
                        "target_name": (
                            target.target_name
                        ),
                    },
                )

                raise

            except Exception:
                logger.exception(
                    "target_monitor_failed",
                    extra={
                        "target_name": (
                            target.target_name
                        ),
                    },
                )

                self.monitor_status = (
                    MonitorStatus.DEGRADED
                )

            await asyncio.sleep(
                target.interval_seconds,
            )


=====================================================
# FACTORIES
=====================================================


def create_monitored_target(
    target_name: str,
    endpoint: str,
    interval_seconds: int = 30,
    expected_status_code: int = 200,
    timeout_seconds: int = 10,
    headers: (
        dict[str, str]
        | None
    ) = None,
    metadata: (
        dict[str, Any]
        | None
    ) = None,
    enabled: bool = True,
) -> MonitoredTarget:
    return MonitoredTarget(
        target_name=target_name,
        endpoint=endpoint,
        interval_seconds=(
            interval_seconds
        ),
        expected_status_code=(
            expected_status_code
        ),
        timeout_seconds=(
            timeout_seconds
        ),
        headers=headers or {},
        metadata=(
            metadata or {}
        ),
        enabled=enabled,
    )


def create_uptime_monitor(
    health_checker: (
        HealthChecker
    ),
) -> UptimeMonitor:
    return UptimeMonitor(
        health_checker=(
            health_checker
        ),
    )