from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

=====================================================
# LOCAL IMPORTS
=====================================================

from domain.ExecutionResult import (
    ExecutionResult,
)
from domain.ExecutionResult import (
    ExecutionStatus,
)
from domain.ExecutionResult import (
    ExecutionOutputType,
)
from domain.ExecutionResult import (
    create_execution_result,
)
from domain.Sandbox import Sandbox
from domain.Sandbox import SandboxStatus
from domain.SandboxPolicy import (
    PolicyDecision,
)
from domain.SandboxPolicy import (
    SandboxPolicy,
)
from domain.SandboxPolicy import (
    SandboxPolicyRequest,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# RUN REQUEST
=====================================================


@dataclass(slots=True)
class RunAgentCodeRequest:
    sandbox: Sandbox
    policy: SandboxPolicy
    command: str
    requested_domains: list[str]
    requested_paths: list[str]
    execution_timeout_seconds: int
    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "sandbox_id": (
                self.sandbox.sandbox_id
            ),
            "command": self.command,
            "requested_domains": (
                self.requested_domains
            ),
            "requested_paths": (
                self.requested_paths
            ),
            "execution_timeout_seconds": (
                self.execution_timeout_seconds
            ),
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
            "command": self.command,
            "requested_domain_count": len(
                self.requested_domains,
            ),
            "requested_path_count": len(
                self.requested_paths,
            ),
        }


=====================================================
# RUN RESULT
=====================================================


@dataclass(slots=True)
class RunAgentCodeResult:
    execution: ExecutionResult
    policy_decision: str
    completed_at: datetime

    def serialize_result(
        self,
    ) -> dict[str, Any]:
        return {
            "execution": (
                self.execution.serialize_result()
            ),
            "policy_decision": (
                self.policy_decision
            ),
            "completed_at": (
                self.completed_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "execution_id": (
                self.execution.execution_id
            ),
            "sandbox_id": (
                self.execution.sandbox_id
            ),
            "status": (
                self.execution.status.value
            ),
            "policy_decision": (
                self.policy_decision
            ),
        }


=====================================================
# AGENT CODE RUNNER
=====================================================


@dataclass(slots=True)
class AgentCodeRunner:
    async def run(
        self,
        request: RunAgentCodeRequest,
    ) -> RunAgentCodeResult:
        logger.info(
            "agent_code_execution_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        sandbox = request.sandbox

        if (
            sandbox.status !=
            SandboxStatus.RUNNING
        ):
            raise RuntimeError(
                "sandbox_not_running"
            )

        policy_request = (
            SandboxPolicyRequest(
                command=request.command,
                requested_domains=(
                    request.requested_domains
                ),
                requested_paths=(
                    request.requested_paths
                ),
                execution_id=None,
                project_id=None,
            )
        )

        policy_result = (
            await request.policy.evaluate(
                request=policy_request,
            )
        )

        execution = (
            create_execution_result(
                sandbox_id=(
                    sandbox.sandbox_id
                ),
                command=request.command,
            )
        )

        if (
            policy_result.decision !=
            PolicyDecision.ALLOW
        ):
            execution.status = (
                ExecutionStatus.TERMINATED
            )

            execution.add_security_event(
                severity=(
                    policy_result.severity.value
                ),
                category="policy_violation",
                message=";".join(
                    policy_result.violations,
                ),
            )

            execution.completed_at = (
                datetime.now(
                    UTC,
                )
            )

            logger.warning(
                "agent_code_execution_blocked",
                extra={
                    "policy_result": (
                        policy_result.snapshot()
                    ),
                },
            )

            return RunAgentCodeResult(
                execution=execution,
                policy_decision=(
                    policy_result.decision.value
                ),
                completed_at=datetime.now(
                    UTC,
                ),
            )

        execution.status = (
            ExecutionStatus.RUNNING
        )

        execution.add_output(
            output_type=(
                ExecutionOutputType.SYSTEM
            ),
            content=(
                "sandbox execution started"
            ),
        )

        try:
            await asyncio.wait_for(
                self._simulate_execution(
                    execution=execution,
                    command=request.command,
                ),
                timeout=(
                    request.execution_timeout_seconds
                ),
            )

            execution.complete(
                exit_code=0,
            )

        except TimeoutError:
            execution.status = (
                ExecutionStatus.TIMED_OUT
            )

            execution.add_security_event(
                severity="high",
                category="execution_timeout",
                message=(
                    "execution exceeded timeout"
                ),
            )

            execution.completed_at = (
                datetime.now(
                    UTC,
                )
            )

            logger.warning(
                "agent_code_execution_timeout",
                extra={
                    "execution_id": (
                        execution.execution_id
                    ),
                },
            )

        except Exception as error:
            logger.exception(
                "agent_code_execution_failed",
                extra={
                    "execution_id": (
                        execution.execution_id
                    ),
                },
            )

            execution.status = (
                ExecutionStatus.FAILED
            )

            execution.add_output(
                output_type=(
                    ExecutionOutputType.STDERR
                ),
                content=str(
                    error,
                ),
            )

            execution.completed_at = (
                datetime.now(
                    UTC,
                )
            )

        result = RunAgentCodeResult(
            execution=execution,
            policy_decision=(
                policy_result.decision.value
            ),
            completed_at=datetime.now(
                UTC,
            ),
        )

        logger.info(
            "agent_code_execution_completed",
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
            "runner": (
                "agent_code_runner"
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    async def _simulate_execution(
        self,
        execution: ExecutionResult,
        command: str,
    ) -> None:
        logger.info(
            "sandbox_command_simulation_started",
            extra={
                "execution_id": (
                    execution.execution_id
                ),
                "command": command,
            },
        )

        await asyncio.sleep(
            0.25,
        )

        execution.add_output(
            output_type=(
                ExecutionOutputType.STDOUT
            ),
            content=(
                f"executed command: "
                f"{command}"
            ),
        )

        await asyncio.sleep(
            0.25,
        )

        execution.resource_usage.cpu_percent = (
            12.5
        )

        execution.resource_usage.memory_mb = (
            128.0
        )

        execution.resource_usage.disk_read_mb = (
            2.1
        )

        execution.resource_usage.disk_write_mb = (
            0.8
        )

        execution.resource_usage.network_ingress_mb = (
            0.0
        )

        execution.resource_usage.network_egress_mb = (
            0.0
        )

        execution.add_output(
            output_type=(
                ExecutionOutputType.SYSTEM
            ),
            content=(
                "sandbox execution finished"
            ),
        )

        logger.info(
            "sandbox_command_simulation_completed",
            extra={
                "execution_id": (
                    execution.execution_id
                ),
            },
        )


=====================================================
# FACTORY
=====================================================


def create_agent_code_runner(
) -> AgentCodeRunner:
    return AgentCodeRunner()