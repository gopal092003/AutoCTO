from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

import structlog
import yaml

from src.domain.TokenUsage import TokenUsage


logger = structlog.get_logger(__name__)


@dataclass(slots=True)
class QuotaViolation:

    quota_category: str

    quota_scope: str

    current_value: int | Decimal

    allowed_value: int | Decimal | str

    utilization_percentage: float

    violation_detected: bool

    enforcement_action: str

    detected_at: datetime

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "quota_category": (
                self.quota_category
            ),
            "quota_scope": (
                self.quota_scope
            ),
            "current_value": str(
                self.current_value
            ),
            "allowed_value": str(
                self.allowed_value
            ),
            "utilization_percentage": (
                self.utilization_percentage
            ),
            "violation_detected": (
                self.violation_detected
            ),
            "enforcement_action": (
                self.enforcement_action
            ),
            "detected_at": (
                self.detected_at.isoformat()
            ),
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class QuotaEvaluation:

    organization_id: str

    organization_plan: str

    total_usage_tokens: int

    total_requests: int

    total_cost: Decimal

    violations: list[
        QuotaViolation
    ]

    enforcement_required: bool

    evaluated_at: datetime

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "organization_id": (
                self.organization_id
            ),
            "organization_plan": (
                self.organization_plan
            ),
            "total_usage_tokens": (
                self.total_usage_tokens
            ),
            "total_requests": (
                self.total_requests
            ),
            "total_cost": str(
                self.total_cost
            ),
            "violations": [
                violation.snapshot()
                for violation in (
                    self.violations
                )
            ],
            "enforcement_required": (
                self.enforcement_required
            ),
            "evaluated_at": (
                self.evaluated_at.isoformat()
            ),
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class QuotaPolicy:

    organization_plan: str

    hourly_token_limit: int | str

    daily_token_limit: int | str

    monthly_token_limit: int | str

    requests_per_minute: int | str

    max_parallel_jobs: int | str

    max_projects: int | str

    max_agents: int | str

    suspend_on_violation: bool

    throttle_on_warning: bool

    alert_threshold_percentage: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "organization_plan": (
                self.organization_plan
            ),
            "hourly_token_limit": str(
                self.hourly_token_limit
            ),
            "daily_token_limit": str(
                self.daily_token_limit
            ),
            "monthly_token_limit": str(
                self.monthly_token_limit
            ),
            "requests_per_minute": str(
                self.requests_per_minute
            ),
            "max_parallel_jobs": str(
                self.max_parallel_jobs
            ),
            "max_projects": str(
                self.max_projects
            ),
            "max_agents": str(
                self.max_agents
            ),
            "suspend_on_violation": (
                self.suspend_on_violation
            ),
            "throttle_on_warning": (
                self.throttle_on_warning
            ),
            "alert_threshold_percentage": (
                self.alert_threshold_percentage
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class QuotaEnforcerMetrics:

    evaluated_organizations: int

    detected_violations: int

    enforced_suspensions: int

    enforced_throttles: int

    total_evaluated_tokens: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "evaluated_organizations": (
                self.evaluated_organizations
            ),
            "detected_violations": (
                self.detected_violations
            ),
            "enforced_suspensions": (
                self.enforced_suspensions
            ),
            "enforced_throttles": (
                self.enforced_throttles
            ),
            "total_evaluated_tokens": (
                self.total_evaluated_tokens
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class QuotaEnforcer:

    config_path: Path

    policies: dict[
        str,
        QuotaPolicy
    ]

    enforcer_lock: asyncio.Lock

    loaded_at: datetime

    evaluated_organizations: int = 0

    detected_violations: int = 0

    enforced_suspensions: int = 0

    enforced_throttles: int = 0

    total_evaluated_tokens: int = 0

    async def load_policies(
        self,
    ) -> None:

        async with self.enforcer_lock:

            logger.info(
                "Loading quota enforcement policies",
                extra={
                    "config_path": str(
                        self.config_path
                    ),
                },
            )

            with self.config_path.open(
                mode="r",
                encoding="utf-8",
            ) as config_file:

                configuration = yaml.safe_load(
                    config_file,
                )

            organization_quotas = (
                configuration[
                    "organization_quotas"
                ]
            )

            loaded_policies: dict[
                str,
                QuotaPolicy,
            ] = {}

            for (
                plan_name,
                plan_configuration,
            ) in (
                organization_quotas.items()
            ):

                token_usage = (
                    plan_configuration[
                        "token_usage"
                    ]
                )

                request_rate = (
                    plan_configuration[
                        "request_rate"
                    ]
                )

                concurrent_executions = (
                    plan_configuration[
                        "concurrent_executions"
                    ]
                )

                agents = (
                    plan_configuration[
                        "agents"
                    ]
                )

                projects = (
                    plan_configuration[
                        "projects"
                    ]
                )

                enforcement = (
                    plan_configuration[
                        "enforcement"
                    ]
                )

                policy = QuotaPolicy(
                    organization_plan=(
                        plan_name
                    ),
                    hourly_token_limit=(
                        token_usage[
                            "hourly"
                        ]
                    ),
                    daily_token_limit=(
                        token_usage[
                            "daily"
                        ]
                    ),
                    monthly_token_limit=(
                        token_usage[
                            "monthly"
                        ]
                    ),
                    requests_per_minute=(
                        request_rate[
                            "per_minute"
                        ]
                    ),
                    max_parallel_jobs=(
                        concurrent_executions[
                            "max_parallel_jobs"
                        ]
                    ),
                    max_projects=(
                        projects[
                            "max_projects"
                        ]
                    ),
                    max_agents=(
                        agents[
                            "max_agents"
                        ]
                    ),
                    suspend_on_violation=(
                        enforcement[
                            "suspend_on_violation"
                        ]
                    ),
                    throttle_on_warning=(
                        enforcement[
                            "throttle_on_warning"
                        ]
                    ),
                    alert_threshold_percentage=(
                        enforcement[
                            "alert_threshold_percentage"
                        ]
                    ),
                )

                loaded_policies[
                    plan_name
                ] = policy

            self.policies = (
                loaded_policies
            )

            self.loaded_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Quota enforcement policies loaded",
                extra={
                    "policy_count": len(
                        loaded_policies
                    ),
                    "loaded_at": (
                        self.loaded_at.isoformat()
                    ),
                },
            )

    async def evaluate_usage(
        self,
        organization_id: str,
        organization_plan: str,
        token_usages: list[
            TokenUsage
        ],
        active_projects: int,
        active_agents: int,
        active_parallel_jobs: int,
    ) -> QuotaEvaluation:

        async with self.enforcer_lock:

            logger.info(
                "Evaluating organization quotas",
                extra={
                    "organization_id": (
                        organization_id
                    ),
                    "organization_plan": (
                        organization_plan
                    ),
                },
            )

            policy = self.policies.get(
                organization_plan,
            )

            if policy is None:

                raise ValueError(
                    f"Quota policy not found for plan: {organization_plan}"
                )

            total_usage_tokens = sum(
                usage.total_tokens
                for usage in token_usages
            )

            total_requests = len(
                token_usages
            )

            total_cost = sum(
                (
                    usage.total_cost
                    for usage in (
                        token_usages
                    )
                ),
                start=Decimal("0"),
            )

            violations: list[
                QuotaViolation
            ] = []

            token_violation = (
                self._evaluate_limit(
                    quota_category=(
                        "monthly_token_usage"
                    ),
                    quota_scope=(
                        organization_plan
                    ),
                    current_value=(
                        total_usage_tokens
                    ),
                    allowed_value=(
                        policy
                        .monthly_token_limit
                    ),
                    suspend_on_violation=(
                        policy
                        .suspend_on_violation
                    ),
                    throttle_on_warning=(
                        policy
                        .throttle_on_warning
                    ),
                    alert_threshold_percentage=(
                        policy
                        .alert_threshold_percentage
                    ),
                )
            )

            if (
                token_violation
                .violation_detected
            ):

                violations.append(
                    token_violation
                )

            project_violation = (
                self._evaluate_limit(
                    quota_category=(
                        "projects"
                    ),
                    quota_scope=(
                        organization_plan
                    ),
                    current_value=(
                        active_projects
                    ),
                    allowed_value=(
                        policy
                        .max_projects
                    ),
                    suspend_on_violation=(
                        policy
                        .suspend_on_violation
                    ),
                    throttle_on_warning=(
                        policy
                        .throttle_on_warning
                    ),
                    alert_threshold_percentage=(
                        policy
                        .alert_threshold_percentage
                    ),
                )
            )

            if (
                project_violation
                .violation_detected
            ):

                violations.append(
                    project_violation
                )

            agent_violation = (
                self._evaluate_limit(
                    quota_category=(
                        "agents"
                    ),
                    quota_scope=(
                        organization_plan
                    ),
                    current_value=(
                        active_agents
                    ),
                    allowed_value=(
                        policy
                        .max_agents
                    ),
                    suspend_on_violation=(
                        policy
                        .suspend_on_violation
                    ),
                    throttle_on_warning=(
                        policy
                        .throttle_on_warning
                    ),
                    alert_threshold_percentage=(
                        policy
                        .alert_threshold_percentage
                    ),
                )
            )

            if (
                agent_violation
                .violation_detected
            ):

                violations.append(
                    agent_violation
                )

            parallel_job_violation = (
                self._evaluate_limit(
                    quota_category=(
                        "parallel_jobs"
                    ),
                    quota_scope=(
                        organization_plan
                    ),
                    current_value=(
                        active_parallel_jobs
                    ),
                    allowed_value=(
                        policy
                        .max_parallel_jobs
                    ),
                    suspend_on_violation=(
                        policy
                        .suspend_on_violation
                    ),
                    throttle_on_warning=(
                        policy
                        .throttle_on_warning
                    ),
                    alert_threshold_percentage=(
                        policy
                        .alert_threshold_percentage
                    ),
                )
            )

            if (
                parallel_job_violation
                .violation_detected
            ):

                violations.append(
                    parallel_job_violation
                )

            enforcement_required = any(
                violation.violation_detected
                for violation in (
                    violations
                )
            )

            evaluation = (
                QuotaEvaluation(
                    organization_id=(
                        organization_id
                    ),
                    organization_plan=(
                        organization_plan
                    ),
                    total_usage_tokens=(
                        total_usage_tokens
                    ),
                    total_requests=(
                        total_requests
                    ),
                    total_cost=(
                        total_cost
                    ),
                    violations=violations,
                    enforcement_required=(
                        enforcement_required
                    ),
                    evaluated_at=datetime.now(
                        tz=UTC,
                    ),
                    metadata={
                        "evaluation_strategy": (
                            "quota_enforcement"
                        ),
                    },
                )
            )

            self.evaluated_organizations += 1

            self.detected_violations += len(
                violations
            )

            self.total_evaluated_tokens += (
                total_usage_tokens
            )

            for violation in violations:

                if (
                    violation
                    .enforcement_action
                    == "suspend"
                ):

                    self.enforced_suspensions += 1

                elif (
                    violation
                    .enforcement_action
                    == "throttle"
                ):

                    self.enforced_throttles += 1

            logger.info(
                "Organization quotas evaluated",
                extra={
                    "organization_id": (
                        organization_id
                    ),
                    "total_usage_tokens": (
                        total_usage_tokens
                    ),
                    "total_requests": (
                        total_requests
                    ),
                    "violations": len(
                        violations
                    ),
                    "enforcement_required": (
                        enforcement_required
                    ),
                },
            )

            return evaluation

    def _evaluate_limit(
        self,
        quota_category: str,
        quota_scope: str,
        current_value: int | Decimal,
        allowed_value: (
            int
            | Decimal
            | str
        ),
        suspend_on_violation: bool,
        throttle_on_warning: bool,
        alert_threshold_percentage: int,
    ) -> QuotaViolation:

        if (
            allowed_value
            == "unlimited"
        ):

            return QuotaViolation(
                quota_category=(
                    quota_category
                ),
                quota_scope=(
                    quota_scope
                ),
                current_value=(
                    current_value
                ),
                allowed_value=(
                    allowed_value
                ),
                utilization_percentage=0.0,
                violation_detected=False,
                enforcement_action=(
                    "none"
                ),
                detected_at=datetime.now(
                    tz=UTC,
                ),
                metadata={
                    "limit_type": (
                        "unlimited"
                    ),
                },
            )

        utilization_percentage = (
            (
                float(current_value)
                / float(allowed_value)
            )
            * 100
        )

        violation_detected = (
            utilization_percentage
            >= alert_threshold_percentage
        )

        enforcement_action = "none"

        if violation_detected:

            if (
                utilization_percentage
                >= 100
                and suspend_on_violation
            ):

                enforcement_action = (
                    "suspend"
                )

            elif (
                throttle_on_warning
            ):

                enforcement_action = (
                    "throttle"
                )

        return QuotaViolation(
            quota_category=(
                quota_category
            ),
            quota_scope=(
                quota_scope
            ),
            current_value=current_value,
            allowed_value=allowed_value,
            utilization_percentage=(
                utilization_percentage
            ),
            violation_detected=(
                violation_detected
            ),
            enforcement_action=(
                enforcement_action
            ),
            detected_at=datetime.now(
                tz=UTC,
            ),
            metadata={
                "threshold_percentage": str(
                    alert_threshold_percentage
                ),
            },
        )

    def metrics(
        self,
    ) -> QuotaEnforcerMetrics:

        return QuotaEnforcerMetrics(
            evaluated_organizations=(
                self.evaluated_organizations
            ),
            detected_violations=(
                self.detected_violations
            ),
            enforced_suspensions=(
                self.enforced_suspensions
            ),
            enforced_throttles=(
                self.enforced_throttles
            ),
            total_evaluated_tokens=(
                self.total_evaluated_tokens
            ),
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "config_path": str(
                self.config_path
            ),
            "policies": {
                policy_name: (
                    policy.snapshot()
                )
                for (
                    policy_name,
                    policy
                ) in self.policies.items()
            },
            "loaded_at": (
                self.loaded_at.isoformat()
            ),
            "metrics": (
                self.metrics().snapshot()
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


async def create_quota_enforcer(
    config_path: Path,
) -> QuotaEnforcer:

    quota_enforcer = QuotaEnforcer(
        config_path=config_path,
        policies={},
        enforcer_lock=asyncio.Lock(),
        loaded_at=datetime.now(
            tz=UTC,
        ),
    )

    await quota_enforcer.load_policies()

    logger.info(
        "Quota enforcer created",
        extra={
            "config_path": str(
                config_path
            ),
            "loaded_policy_count": len(
                quota_enforcer.policies
            ),
        },
    )

    return quota_enforcer