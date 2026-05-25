from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import logging
import time
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any

=====================================================
# THIRD PARTY IMPORTS
=====================================================

import httpx

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# HEALTH STATUS
=====================================================


class HealthStatus(
    str,
    Enum,
):
    HEALTHY = "healthy"

    DEGRADED = "degraded"

    UNHEALTHY = "unhealthy"

    TIMEOUT = "timeout"

    UNKNOWN = "unknown"


=====================================================
# HEALTH CHECK TARGET
=====================================================


@dataclass(slots=True)
class HealthCheckTarget:
    target_name: str

    endpoint: str

    expected_status_code: int

    timeout_seconds: int

    headers: dict[str, str]

    metadata: dict[str, Any]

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
        }


=====================================================
# HEALTH CHECK RESULT
=====================================================


@dataclass(slots=True)
class HealthCheckResult:
    target_name: str

    endpoint: str

    status: HealthStatus

    response_time_ms: float

    status_code: int | None

    response_payload: (
        dict[str, Any]
        | None
    )

    checked_at: datetime

    error_message: str | None = None

    metadata: dict[str, Any] | None = None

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
            "status": (
                self.status.value
            ),
            "response_time_ms": (
                self.response_time_ms
            ),
            "status_code": (
                self.status_code
            ),
            "response_payload": (
                self.response_payload
            ),
            "checked_at": (
                self.checked_at.isoformat()
            ),
            "error_message": (
                self.error_message
            ),
            "metadata": (
                self.metadata
                or {}
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "target_name": (
                self.target_name
            ),
            "status": (
                self.status.value
            ),
            "response_time_ms": (
                self.response_time_ms
            ),
            "status_code": (
                self.status_code
            ),
        }


=====================================================
# HEALTH CHECKER
=====================================================


@dataclass(slots=True)
class HealthChecker:
    default_timeout_seconds: (
        int
    ) = 10

    async def check_target(
        self,
        target: (
            HealthCheckTarget
        ),
    ) -> HealthCheckResult:
        logger.info(
            "healthcheck_started",
            extra={
                "target": (
                    target.serialize()
                ),
            },
        )

        started_at = (
            time.monotonic()
        )

        try:
            async with httpx.AsyncClient(
                timeout=(
                    target.timeout_seconds
                ),
            ) as client:
                response = (
                    await client.get(
                        target.endpoint,
                        headers=(
                            target.headers
                        ),
                    )
                )

                response_time_ms = (
                    (
                        time.monotonic()
                        - started_at
                    )
                    * 1000
                )

                payload = (
                    self._parse_response(
                        response,
                    )
                )

                if (
                    response.status_code
                    == target.expected_status_code
                ):
                    status = (
                        self._determine_health_status(
                            response_time_ms
                        )
                    )

                else:
                    status = (
                        HealthStatus.UNHEALTHY
                    )

                result = (
                    HealthCheckResult(
                        target_name=(
                            target.target_name
                        ),
                        endpoint=(
                            target.endpoint
                        ),
                        status=status,
                        response_time_ms=(
                            round(
                                response_time_ms,
                                2,
                            )
                        ),
                        status_code=(
                            response.status_code
                        ),
                        response_payload=(
                            payload
                        ),
                        checked_at=(
                            datetime.now(
                                UTC,
                            )
                        ),
                        metadata=(
                            target.metadata
                        ),
                    )
                )

        except httpx.TimeoutException:
            logger.exception(
                "healthcheck_timeout",
                extra={
                    "target_name": (
                        target.target_name
                    ),
                },
            )

            result = (
                HealthCheckResult(
                    target_name=(
                        target.target_name
                    ),
                    endpoint=(
                        target.endpoint
                    ),
                    status=(
                        HealthStatus.TIMEOUT
                    ),
                    response_time_ms=(
                        (
                            target.timeout_seconds
                        )
                        * 1000
                    ),
                    status_code=None,
                    response_payload=None,
                    checked_at=(
                        datetime.now(
                            UTC,
                        )
                    ),
                    error_message=(
                        "healthcheck_timeout"
                    ),
                    metadata=(
                        target.metadata
                    ),
                )
            )

        except Exception as error:
            logger.exception(
                "healthcheck_failed",
                extra={
                    "target_name": (
                        target.target_name
                    ),
                },
            )

            result = (
                HealthCheckResult(
                    target_name=(
                        target.target_name
                    ),
                    endpoint=(
                        target.endpoint
                    ),
                    status=(
                        HealthStatus.UNHEALTHY
                    ),
                    response_time_ms=0.0,
                    status_code=None,
                    response_payload=None,
                    checked_at=(
                        datetime.now(
                            UTC,
                        )
                    ),
                    error_message=str(
                        error,
                    ),
                    metadata=(
                        target.metadata
                    ),
                )
            )

        logger.info(
            "healthcheck_completed",
            extra={
                "result": (
                    result.snapshot()
                ),
            },
        )

        return result

    async def check_targets(
        self,
        targets: list[
            HealthCheckTarget
        ],
    ) -> list[
        HealthCheckResult
    ]:
        logger.info(
            "batch_healthcheck_started",
            extra={
                "target_count": len(
                    targets,
                ),
            },
        )

        results = (
            await asyncio.gather(
                *[
                    self.check_target(
                        target,
                    )
                    for target in (
                        targets
                    )
                ]
            )
        )

        logger.info(
            "batch_healthcheck_completed",
            extra={
                "healthy_targets": len(
                    [
                        result
                        for result in (
                            results
                        )
                        if (
                            result.status
                            == HealthStatus.HEALTHY
                        )
                    ]
                ),
                "unhealthy_targets": len(
                    [
                        result
                        for result in (
                            results
                        )
                        if (
                            result.status
                            != HealthStatus.HEALTHY
                        )
                    ]
                ),
            },
        )

        return results

    async def readiness_check(
        self,
        endpoint: str,
        headers: (
            dict[str, str]
            | None
        ) = None,
    ) -> HealthCheckResult:
        target = (
            HealthCheckTarget(
                target_name=(
                    "readiness"
                ),
                endpoint=endpoint,
                expected_status_code=200,
                timeout_seconds=(
                    self.default_timeout_seconds
                ),
                headers=headers or {},
                metadata={
                    "probe_type": (
                        "readiness"
                    ),
                },
            )
        )

        return (
            await self.check_target(
                target,
            )
        )

    async def liveness_check(
        self,
        endpoint: str,
        headers: (
            dict[str, str]
            | None
        ) = None,
    ) -> HealthCheckResult:
        target = (
            HealthCheckTarget(
                target_name=(
                    "liveness"
                ),
                endpoint=endpoint,
                expected_status_code=200,
                timeout_seconds=(
                    self.default_timeout_seconds
                ),
                headers=headers or {},
                metadata={
                    "probe_type": (
                        "liveness"
                    ),
                },
            )
        )

        return (
            await self.check_target(
                target,
            )
        )

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "service": (
                "health_checker"
            ),
            "default_timeout_seconds": (
                self.default_timeout_seconds
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    =================================================
    # INTERNAL OPERATIONS
    =================================================

    def _determine_health_status(
        self,
        response_time_ms: float,
    ) -> HealthStatus:
        if response_time_ms < 500:
            return HealthStatus.HEALTHY

        if response_time_ms < 2000:
            return HealthStatus.DEGRADED

        return HealthStatus.UNHEALTHY

    def _parse_response(
        self,
        response: httpx.Response,
    ) -> (
        dict[str, Any]
        | None
    ):
        try:
            payload = (
                response.json()
            )

            if isinstance(
                payload,
                dict,
            ):
                return payload

            return {
                "response": payload,
            }

        except Exception:
            return {
                "text": (
                    response.text[
                        :1000
                    ]
                ),
            }


=====================================================
# FACTORIES
=====================================================


def create_health_check_target(
    target_name: str,
    endpoint: str,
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
) -> HealthCheckTarget:
    return HealthCheckTarget(
        target_name=target_name,
        endpoint=endpoint,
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
    )


def create_health_checker(
    default_timeout_seconds: int = 10,
) -> HealthChecker:
    return HealthChecker(
        default_timeout_seconds=(
            default_timeout_seconds
        ),
    )