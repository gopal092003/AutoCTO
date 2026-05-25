from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import json
import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

=====================================================
# THIRD PARTY IMPORTS
=====================================================

import httpx
from tenacity import retry
from tenacity import retry_if_exception_type
from tenacity import stop_after_attempt
from tenacity import wait_exponential

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# OPA REQUEST
=====================================================


@dataclass(slots=True)
class OPAEvaluationRequest:
    policy_path: str

    input_payload: dict[str, Any]

    query: str

    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "policy_path": (
                self.policy_path
            ),
            "query": self.query,
            "input_payload": (
                self.input_payload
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
            "query": self.query,
            "input_keys": list(
                self.input_payload.keys(),
            ),
        }


=====================================================
# OPA RESPONSE
=====================================================


@dataclass(slots=True)
class OPAEvaluationResponse:
    allowed: bool

    result: dict[str, Any]

    status_code: int

    latency_ms: float

    evaluated_at: datetime

    def serialize_response(
        self,
    ) -> dict[str, Any]:
        return {
            "allowed": (
                self.allowed
            ),
            "result": self.result,
            "status_code": (
                self.status_code
            ),
            "latency_ms": (
                self.latency_ms
            ),
            "evaluated_at": (
                self.evaluated_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "allowed": (
                self.allowed
            ),
            "status_code": (
                self.status_code
            ),
            "latency_ms": (
                self.latency_ms
            ),
        }


=====================================================
# OPA CLIENT
=====================================================


@dataclass(slots=True)
class OPAClient:
    base_url: str

    timeout_seconds: int

    client: httpx.AsyncClient

    @retry(
        retry=retry_if_exception_type(
            httpx.HTTPError,
        ),
        wait=wait_exponential(
            multiplier=1,
            min=1,
            max=10,
        ),
        stop=stop_after_attempt(
            3,
        ),
        reraise=True,
    )
    async def evaluate_policy(
        self,
        request: (
            OPAEvaluationRequest
        ),
    ) -> OPAEvaluationResponse:
        logger.info(
            "opa_policy_evaluation_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        started_at = datetime.now(
            UTC,
        )

        endpoint = (
            f"{self.base_url}"
            f"/v1/data/"
            f"{request.policy_path}"
        )

        payload = {
            "input": (
                request.input_payload
            ),
        }

        try:
            response = (
                await self.client.post(
                    endpoint,
                    json=payload,
                    timeout=(
                        self.timeout_seconds
                    ),
                )
            )

            latency_ms = (
                (
                    datetime.now(
                        UTC,
                    ) - started_at
                ).total_seconds()
                * 1000
            )

            response.raise_for_status()

            result_payload = (
                response.json()
            )

            result = (
                OPAEvaluationResponse(
                    allowed=bool(
                        result_payload.get(
                            "result",
                            False,
                        )
                    ),
                    result=result_payload,
                    status_code=(
                        response.status_code
                    ),
                    latency_ms=(
                        latency_ms
                    ),
                    evaluated_at=(
                        datetime.now(
                            UTC,
                        )
                    ),
                )
            )

            logger.info(
                "opa_policy_evaluation_completed",
                extra={
                    "response": (
                        result.snapshot()
                    ),
                },
            )

            return result

        except httpx.HTTPError:
            logger.exception(
                "opa_policy_evaluation_failed",
                extra={
                    "endpoint": endpoint,
                    "policy_path": (
                        request.policy_path
                    ),
                },
            )

            raise

    async def healthcheck(
        self,
    ) -> bool:
        endpoint = (
            f"{self.base_url}/health"
        )

        try:
            response = (
                await self.client.get(
                    endpoint,
                    timeout=(
                        self.timeout_seconds
                    ),
                )
            )

            return (
                response.status_code
                == 200
            )

        except Exception:
            logger.exception(
                "opa_healthcheck_failed",
            )

            return False

    async def load_policy(
        self,
        policy_name: str,
        rego_content: str,
    ) -> bool:
        logger.info(
            "opa_policy_load_started",
            extra={
                "policy_name": (
                    policy_name
                ),
            },
        )

        endpoint = (
            f"{self.base_url}"
            f"/v1/policies/"
            f"{policy_name}"
        )

        payload = rego_content.encode(
            "utf-8",
        )

        try:
            response = (
                await self.client.put(
                    endpoint,
                    content=payload,
                    headers={
                        "Content-Type": (
                            "text/plain"
                        ),
                    },
                    timeout=(
                        self.timeout_seconds
                    ),
                )
            )

            success = (
                response.status_code
                in [200, 201]
            )

            logger.info(
                "opa_policy_load_completed",
                extra={
                    "policy_name": (
                        policy_name
                    ),
                    "success": success,
                    "status_code": (
                        response.status_code
                    ),
                },
            )

            return success

        except Exception:
            logger.exception(
                "opa_policy_load_failed",
                extra={
                    "policy_name": (
                        policy_name
                    ),
                },
            )

            return False

    async def list_policies(
        self,
    ) -> dict[str, Any]:
        endpoint = (
            f"{self.base_url}"
            f"/v1/policies"
        )

        try:
            response = (
                await self.client.get(
                    endpoint,
                    timeout=(
                        self.timeout_seconds
                    ),
                )
            )

            response.raise_for_status()

            return response.json()

        except Exception:
            logger.exception(
                "opa_list_policies_failed",
            )

            return {}

    async def delete_policy(
        self,
        policy_name: str,
    ) -> bool:
        logger.warning(
            "opa_policy_delete_started",
            extra={
                "policy_name": (
                    policy_name
                ),
            },
        )

        endpoint = (
            f"{self.base_url}"
            f"/v1/policies/"
            f"{policy_name}"
        )

        try:
            response = (
                await self.client.delete(
                    endpoint,
                    timeout=(
                        self.timeout_seconds
                    ),
                )
            )

            success = (
                response.status_code
                in [200, 204]
            )

            logger.warning(
                "opa_policy_delete_completed",
                extra={
                    "policy_name": (
                        policy_name
                    ),
                    "success": success,
                },
            )

            return success

        except Exception:
            logger.exception(
                "opa_policy_delete_failed",
                extra={
                    "policy_name": (
                        policy_name
                    ),
                },
            )

            return False

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "client": "opa_client",
            "base_url": (
                self.base_url
            ),
            "timeout_seconds": (
                self.timeout_seconds
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    async def close(
        self,
    ) -> None:
        await self.client.aclose()


=====================================================
# FACTORY
=====================================================


def create_opa_client(
    base_url: str = (
        "http://localhost:8181"
    ),
    timeout_seconds: int = 30,
) -> OPAClient:
    client = httpx.AsyncClient(
        headers={
            "Content-Type": (
                "application/json"
            ),
        },
    )

    return OPAClient(
        base_url=base_url,
        timeout_seconds=(
            timeout_seconds
        ),
        client=client,
    )