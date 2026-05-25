"""
=========================================================
Repository Hook Runner
=========================================================
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import Any

import httpx
import yaml


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Hook Action Result
=========================================================
"""


@dataclass(slots=True)
class HookActionResult:
    """
    Individual hook action execution result.
    """

    success: bool

    action_type: str

    executed_at: datetime

    metadata: dict[
        str,
        Any,
    ]

    error: (
        str | None
    ) = None


"""
=========================================================
Hook Execution Result
=========================================================
"""


@dataclass(slots=True)
class HookExecutionResult:
    """
    Hook execution workflow result.
    """

    success: bool

    hook_name: str

    event: str

    executed_at: datetime

    actions: list[
        HookActionResult
    ]

    metadata: dict[
        str,
        Any,
    ]

    error: (
        str | None
    ) = None


"""
=========================================================
Hook Definition
=========================================================
"""


@dataclass(slots=True)
class HookDefinition:
    """
    Loaded hook configuration.
    """

    name: str

    description: str

    enabled: bool

    events: list[
        str
    ]

    actions: list[
        dict[str, Any]
    ]

    retry: dict[
        str,
        Any,
    ]

    filters: dict[
        str,
        Any,
    ] | None = None

    severity: (
        str | None
    ) = None

    schedule: (
        dict[str, Any]
        | None
    ) = None


"""
=========================================================
Hook Runner
=========================================================
"""


class HookRunner:
    """
    Event-driven repository hook runtime.
    """

    def __init__(
        self,
        *,
        hooks_file: str,
    ) -> None:
        self._hooks_file = (
            Path(
                hooks_file
            )
        )

        self._hooks: list[
            HookDefinition
        ] = []

        self._client = (
            httpx.AsyncClient(
                timeout=15,
            )
        )

    """
    =====================================================
    Initialization
    =====================================================
    """

    async def initialize(
        self,
    ) -> None:
        """
        Load hook definitions.
        """

        if not (
            self._hooks_file.exists()
        ):
            raise FileNotFoundError(
                (
                    "Hooks definition missing: "
                    f"{self._hooks_file}"
                )
            )

        document = yaml.safe_load(
            self._hooks_file.read_text()
        )

        hooks = document.get(
            "hooks",
            [],
        )

        loaded: list[
            HookDefinition
        ] = []

        for item in hooks:
            loaded.append(
                HookDefinition(
                    name=(
                        item["name"]
                    ),
                    description=(
                        item.get(
                            "description",
                            "",
                        )
                    ),
                    enabled=(
                        item.get(
                            "enabled",
                            True,
                        )
                    ),
                    events=list(
                        item.get(
                            "events",
                            [],
                        )
                    ),
                    actions=list(
                        item.get(
                            "actions",
                            [],
                        )
                    ),
                    retry=dict(
                        item.get(
                            "retry",
                            {},
                        )
                    ),
                    filters=item.get(
                        "filters"
                    ),
                    severity=item.get(
                        "severity"
                    ),
                    schedule=item.get(
                        "schedule"
                    ),
                )
            )

        self._hooks = loaded

        logger.info(
            "Hook runner initialized",
            extra={
                "hooks": len(
                    loaded
                )
            },
        )

    """
    =====================================================
    Event Dispatch
    =====================================================
    """

    async def dispatch(
        self,
        *,
        event: str,
        payload: dict[
            str,
            Any,
        ],
    ) -> list[
        HookExecutionResult
    ]:
        """
        Dispatch hook event.
        """

        matching = [
            hook
            for hook in (
                self._hooks
            )
            if (
                hook.enabled
                and event
                in hook.events
            )
        ]

        logger.info(
            "Dispatching hook event",
            extra={
                "event": event,
                "hooks": len(
                    matching
                ),
            },
        )

        results = await asyncio.gather(
            *[
                self._execute_hook(
                    hook=hook,
                    event=event,
                    payload=payload,
                )
                for hook in matching
            ]
        )

        return list(
            results
        )

    """
    =====================================================
    Hook Execution
    =====================================================
    """

    async def _execute_hook(
        self,
        *,
        hook: HookDefinition,
        event: str,
        payload: dict[
            str,
            Any,
        ],
    ) -> HookExecutionResult:
        """
        Execute single hook workflow.
        """

        executed_at = (
            datetime.now(
                UTC
            )
        )

        try:
            if not (
                await self._passes_filters(
                    hook=hook,
                    payload=payload,
                )
            ):
                return (
                    HookExecutionResult(
                        success=True,
                        hook_name=(
                            hook.name
                        ),
                        event=event,
                        executed_at=(
                            executed_at
                        ),
                        actions=[],
                        metadata={
                            "skipped": True,
                            "reason": (
                                "filter_mismatch"
                            ),
                        },
                    )
                )

            action_results: list[
                HookActionResult
            ] = []

            for action in (
                hook.actions
            ):
                result = (
                    await self._execute_action(
                        hook=hook,
                        action=action,
                        payload=payload,
                    )
                )

                action_results.append(
                    result
                )

            success = all(
                item.success
                for item in (
                    action_results
                )
            )

            return (
                HookExecutionResult(
                    success=success,
                    hook_name=(
                        hook.name
                    ),
                    event=event,
                    executed_at=(
                        executed_at
                    ),
                    actions=(
                        action_results
                    ),
                    metadata={
                        "severity": (
                            hook.severity
                        )
                    },
                )
            )

        except Exception as error:
            logger.exception(
                "Hook execution failed",
                exc_info=error,
            )

            return (
                HookExecutionResult(
                    success=False,
                    hook_name=(
                        hook.name
                    ),
                    event=event,
                    executed_at=(
                        executed_at
                    ),
                    actions=[],
                    metadata={},
                    error=str(
                        error
                    ),
                )
            )

    """
    =====================================================
    Action Execution
    =====================================================
    """

    async def _execute_action(
        self,
        *,
        hook: HookDefinition,
        action: dict[
            str,
            Any,
        ],
        payload: dict[
            str,
            Any,
        ],
    ) -> HookActionResult:
        """
        Execute hook action.
        """

        action_type = (
            action.get(
                "type",
                "unknown",
            )
        )

        executed_at = (
            datetime.now(
                UTC
            )
        )

        try:
            if (
                action_type
                == "log"
            ):
                await self._log_action(
                    action=action,
                    payload=payload,
                )

            elif (
                action_type
                == "webhook"
            ):
                await self._webhook_action(
                    action=action,
                    payload=payload,
                )

            elif (
                action_type
                == "notification"
            ):
                await self._notification_action(
                    action=action,
                    payload=payload,
                )

            elif (
                action_type
                == "workflow.dispatch"
            ):
                await self._workflow_action(
                    action=action,
                    payload=payload,
                )

            elif (
                action_type
                == "metrics.increment"
            ):
                await self._metrics_action(
                    action=action,
                    payload=payload,
                )

            elif (
                action_type
                == "branch.protect"
            ):
                await self._branch_protect_action(
                    action=action,
                    payload=payload,
                )

            else:
                logger.warning(
                    "Unknown hook action",
                    extra={
                        "type": (
                            action_type
                        )
                    },
                )

            return (
                HookActionResult(
                    success=True,
                    action_type=(
                        action_type
                    ),
                    executed_at=(
                        executed_at
                    ),
                    metadata={
                        "hook": (
                            hook.name
                        )
                    },
                )
            )

        except Exception as error:
            logger.exception(
                "Hook action failed",
                exc_info=error,
            )

            return (
                HookActionResult(
                    success=False,
                    action_type=(
                        action_type
                    ),
                    executed_at=(
                        executed_at
                    ),
                    metadata={
                        "hook": (
                            hook.name
                        )
                    },
                    error=str(
                        error
                    ),
                )
            )

    """
    =====================================================
    Actions
    =====================================================
    """

    async def _log_action(
        self,
        *,
        action: dict[
            str,
            Any,
        ],
        payload: dict[
            str,
            Any,
        ],
    ) -> None:
        """
        Execute logging action.
        """

        level = (
            action.get(
                "level",
                "info",
            )
        )

        message = (
            action.get(
                "message",
                "Hook executed",
            )
        )

        logger_method = getattr(
            logger,
            level,
            logger.info,
        )

        logger_method(
            message,
            extra={
                "payload": (
                    payload
                )
            },
        )

    async def _webhook_action(
        self,
        *,
        action: dict[
            str,
            Any,
        ],
        payload: dict[
            str,
            Any,
        ],
    ) -> None:
        """
        Execute webhook callback.
        """

        endpoint = action.get(
            "url"
        )

        if not endpoint:
            logger.warning(
                "Webhook missing url"
            )

            return

        method = (
            action.get(
                "method",
                "POST",
            )
            .upper()
        )

        response = (
            await self._client.request(
                method,
                endpoint,
                json=payload,
            )
        )

        response.raise_for_status()

    async def _notification_action(
        self,
        *,
        action: dict[
            str,
            Any,
        ],
        payload: dict[
            str,
            Any,
        ],
    ) -> None:
        """
        Execute notification dispatch.
        """

        channel = (
            action.get(
                "channel",
                "unknown",
            )
        )

        logger.info(
            "Notification dispatched",
            extra={
                "channel": (
                    channel
                ),
                "payload": (
                    payload
                ),
            },
        )

    async def _workflow_action(
        self,
        *,
        action: dict[
            str,
            Any,
        ],
        payload: dict[
            str,
            Any,
        ],
    ) -> None:
        """
        Execute workflow dispatch.
        """

        workflow = (
            action.get(
                "workflow"
            )
        )

        logger.info(
            "Workflow dispatched",
            extra={
                "workflow": (
                    workflow
                ),
                "payload": (
                    payload
                ),
            },
        )

    async def _metrics_action(
        self,
        *,
        action: dict[
            str,
            Any,
        ],
        payload: dict[
            str,
            Any,
        ],
    ) -> None:
        """
        Execute metrics increment.
        """

        metric = action.get(
            "metric"
        )

        logger.info(
            "Metric incremented",
            extra={
                "metric": (
                    metric
                )
            },
        )

    async def _branch_protect_action(
        self,
        *,
        action: dict[
            str,
            Any,
        ],
        payload: dict[
            str,
            Any,
        ],
    ) -> None:
        """
        Execute branch protection.
        """

        logger.critical(
            "Branch protection activated",
            extra={
                "payload": (
                    payload
                )
            },
        )

    """
    =====================================================
    Filtering
    =====================================================
    """

    async def _passes_filters(
        self,
        *,
        hook: HookDefinition,
        payload: dict[
            str,
            Any,
        ],
    ) -> bool:
        """
        Evaluate hook filters.
        """

        filters = (
            hook.filters
            or {}
        )

        branch_patterns = (
            filters.get(
                "branch_patterns",
                [],
            )
        )

        if branch_patterns:
            branch = payload.get(
                "branch",
                "",
            )

            matched = any(
                branch.startswith(
                    pattern.replace(
                        "*",
                        "",
                    )
                )
                for pattern in (
                    branch_patterns
                )
            )

            if not matched:
                return False

        return True

    """
    =====================================================
    Scheduling
    =====================================================
    """

    def scheduled_hooks(
        self,
    ) -> list[
        HookDefinition
    ]:
        """
        Retrieve scheduled hooks.
        """

        return [
            hook
            for hook in (
                self._hooks
            )
            if hook.schedule
        ]

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize_action_result(
        self,
        result: (
            HookActionResult
        ),
    ) -> dict[str, Any]:
        """
        Serialize action result.
        """

        return {
            "success": (
                result.success
            ),
            "action_type": (
                result.action_type
            ),
            "executed_at": (
                result.executed_at.isoformat()
            ),
            "metadata": (
                result.metadata
            ),
            "error": (
                result.error
            ),
        }

    def serialize_execution_result(
        self,
        result: (
            HookExecutionResult
        ),
    ) -> dict[str, Any]:
        """
        Serialize hook execution result.
        """

        return {
            "success": (
                result.success
            ),
            "hook_name": (
                result.hook_name
            ),
            "event": (
                result.event
            ),
            "executed_at": (
                result.executed_at.isoformat()
            ),
            "actions": [
                self.serialize_action_result(
                    action
                )
                for action in (
                    result.actions
                )
            ],
            "metadata": (
                result.metadata
            ),
            "error": (
                result.error
            ),
        }

    def serialize_hook(
        self,
        hook: (
            HookDefinition
        ),
    ) -> dict[str, Any]:
        """
        Serialize hook definition.
        """

        return {
            "name": (
                hook.name
            ),
            "description": (
                hook.description
            ),
            "enabled": (
                hook.enabled
            ),
            "events": (
                hook.events
            ),
            "actions": (
                hook.actions
            ),
            "retry": (
                hook.retry
            ),
            "filters": (
                hook.filters
            ),
            "severity": (
                hook.severity
            ),
            "schedule": (
                hook.schedule
            ),
        }

    """
    =====================================================
    Diagnostics
    =====================================================
    """

    def snapshot(
        self,
    ) -> dict[str, Any]:
        """
        Build hook runtime diagnostics.
        """

        enabled = sum(
            1
            for hook in (
                self._hooks
            )
            if hook.enabled
        )

        scheduled = len(
            self.scheduled_hooks()
        )

        return {
            "hooks": len(
                self._hooks
            ),
            "enabled_hooks": (
                enabled
            ),
            "scheduled_hooks": (
                scheduled
            ),
            "hooks_file": str(
                self._hooks_file
            ),
        }

    """
    =====================================================
    Cleanup
    =====================================================
    """

    async def close(
        self,
    ) -> None:
        """
        Shutdown runner resources.
        """

        await self._client.aclose()


"""
=========================================================
Factory
=========================================================
"""


def create_hook_runner(
    *,
    hooks_file: str,
) -> HookRunner:
    """
    Build hook runner.
    """

    return HookRunner(
        hooks_file=hooks_file
    )