from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import logging
import time
import uuid
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

=====================================================
# LOCAL IMPORTS
=====================================================

from infrastructure.opa_client import (
    OPAClient,
)
from infrastructure.opa_client import (
    OPAEvaluationRequest,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# INTERCEPTION RESULT
=====================================================


@dataclass(slots=True)
class RuntimeInterceptionResult:
    interception_id: str

    allowed: bool

    policy_path: str

    execution_id: str | None

    violations: list[str]

    warnings: list[str]

    metadata: dict[str, Any]

    evaluated_at: datetime

    latency_ms: float

    def serialize_result(
        self,
    ) -> dict[str, Any]:
        return {
            "interception_id": (
                self.interception_id
            ),
            "allowed": (
                self.allowed
            ),
            "policy_path": (
                self.policy_path
            ),
            "execution_id": (
                self.execution_id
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
            "evaluated_at": (
                self.evaluated_at.isoformat()
            ),
            "latency_ms": (
                self.latency_ms
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "interception_id": (
                self.interception_id
            ),
            "allowed": (
                self.allowed
            ),
            "policy_path": (
                self.policy_path
            ),
            "violation_count": len(
                self.violations,
            ),
            "warning_count": len(
                self.warnings,
            ),
            "latency_ms": (
                self.latency_ms
            ),
        }


=====================================================
# RUNTIME INTERCEPTION REQUEST
=====================================================


@dataclass(slots=True)
class RuntimeInterceptionRequest:
    policy_path: str

    execution_id: str | None

    payload: dict[str, Any]

    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "policy_path": (
                self.policy_path
            ),
            "execution_id": (
                self.execution_id
            ),
            "payload": (
                self.payload
            ),
            "metadata": (
                self.metadata or {}
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "policy_path": (
                self.policy_path
            ),
            "execution_id": (
                self.execution_id
            ),
            "payload_keys": list(
                self.payload.keys(),
            ),
        }


=====================================================
# POLICY INTERCEPTOR
=====================================================


@dataclass(slots=True)
class RuntimePolicyInterceptor:
    opa_client: OPAClient

    max_parallel_evaluations: int = 32

    async def intercept(
        self,
        request: (
            RuntimeInterceptionRequest
        ),
    ) -> RuntimeInterceptionResult:
        logger.info(
            "runtime_policy_interception_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        started_at = time.perf_counter()

        opa_request = (
            OPAEvaluationRequest(
                policy_path=(
                    request.policy_path
                ),
                query="data",
                input_payload=(
                    request.payload
                ),
                metadata=(
                    request.metadata
                    or {}
                ),
            )
        )

        response = (
            await self.opa_client.evaluate_policy(
                request=opa_request,
            )
        )

        result_payload = (
            response.result.get(
                "result",
                {},
            )
        )

        violations = (
            self._extract_violations(
                result_payload,
            )
        )

        warnings = (
            self._extract_warnings(
                result_payload,
            )
        )

        latency_ms = (
            (
                time.perf_counter()
                - started_at
            )
            * 1000
        )

        result = (
            RuntimeInterceptionResult(
                interception_id=str(
                    uuid.uuid4(),
                ),
                allowed=(
                    response.allowed
                ),
                policy_path=(
                    request.policy_path
                ),
                execution_id=(
                    request.execution_id
                ),
                violations=(
                    violations
                ),
                warnings=(
                    warnings
                ),
                metadata={
                    "opa_status_code": (
                        response.status_code
                    ),
                    "opa_latency_ms": (
                        response.latency_ms
                    ),
                    "query": (
                        opa_request.query
                    ),
                },
                evaluated_at=(
                    datetime.now(
                        UTC,
                    )
                ),
                latency_ms=(
                    latency_ms
                ),
            )
        )

        if result.allowed:
            logger.info(
                "runtime_policy_interception_allowed",
                extra={
                    "result": (
                        result.snapshot()
                    ),
                },
            )

        else:
            logger.warning(
                "runtime_policy_interception_denied",
                extra={
                    "result": (
                        result.snapshot()
                    ),
                },
            )

        return result

    async def intercept_batch(
        self,
        requests: list[
            RuntimeInterceptionRequest
        ],
    ) -> list[
        RuntimeInterceptionResult
    ]:
        logger.info(
            "runtime_policy_batch_interception_started",
            extra={
                "request_count": len(
                    requests,
                ),
            },
        )

        semaphore = asyncio.Semaphore(
            self.max_parallel_evaluations,
        )

        async def evaluate_request(
            request: (
                RuntimeInterceptionRequest
            ),
        ) -> (
            RuntimeInterceptionResult
        ):
            async with semaphore:
                return (
                    await self.intercept(
                        request=request,
                    )
                )

        results = await asyncio.gather(
            *[
                evaluate_request(
                    request,
                )
                for request in (
                    requests
                )
            ],
        )

        logger.info(
            "runtime_policy_batch_interception_completed",
            extra={
                "result_count": len(
                    results,
                ),
            },
        )

        return results

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "service": (
                "runtime_policy_interceptor"
            ),
            "max_parallel_evaluations": (
                self.max_parallel_evaluations
            ),
            "opa_client": (
                await self.opa_client.snapshot()
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    def _extract_violations(
        self,
        result_payload: dict[str, Any],
    ) -> list[str]:
        deny = result_payload.get(
            "deny",
            [],
        )

        if isinstance(
            deny,
            list,
        ):
            return [
                str(item)
                for item in deny
            ]

        return []

    def _extract_warnings(
        self,
        result_payload: dict[str, Any],
    ) -> list[str]:
        warnings = result_payload.get(
            "warnings",
            [],
        )

        if isinstance(
            warnings,
            list,
        ):
            return [
                str(item)
                for item in warnings
            ]

        return []


=====================================================
# FACTORY
=====================================================


def create_runtime_policy_interceptor(
    opa_client: OPAClient,
) -> RuntimePolicyInterceptor:
    return (
        RuntimePolicyInterceptor(
            opa_client=opa_client,
        )
    )