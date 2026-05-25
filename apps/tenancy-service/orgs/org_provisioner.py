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
# APPLICATION IMPORTS
=====================================================

from src.application.provision_org import (
    OrganizationProvisioner,
)
from src.application.provision_org import (
    ProvisionOrganizationRequest,
)
from src.application.provision_org import (
    ProvisionOrganizationResponse,
)

=====================================================
# DOMAIN IMPORTS
=====================================================

from src.domain.Organization import (
    Organization,
)
from src.domain.Organization import (
    OrganizationStatus,
)

from src.domain.Tenant import (
    Tenant,
)

=====================================================
# ORG MANAGER IMPORTS
=====================================================

from orgs.org_manager import (
    OrganizationManager,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# PROVISIONING JOB STATUS
=====================================================


class ProvisioningJobStatus:
    PENDING = "pending"

    RUNNING = "running"

    COMPLETED = "completed"

    FAILED = "failed"


=====================================================
# PROVISIONING JOB
=====================================================


@dataclass(slots=True)
class ProvisioningJob:
    job_id: str

    organization_slug: str

    status: str

    started_at: datetime

    completed_at: (
        datetime | None
    )

    error_message: (
        str | None
    )

    metadata: dict[str, Any]

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "job_id": (
                self.job_id
            ),
            "organization_slug": (
                self.organization_slug
            ),
            "status": (
                self.status
            ),
            "started_at": (
                self.started_at.isoformat()
            ),
            "completed_at": (
                self.completed_at.isoformat()
                if self.completed_at
                else None
            ),
            "error_message": (
                self.error_message
            ),
            "metadata": (
                self.metadata
            ),
        }


=====================================================
# ORG PROVISIONER
=====================================================


@dataclass(slots=True)
class OrgProvisioner:
    organization_manager: (
        OrganizationManager
    )

    organization_provisioner: (
        OrganizationProvisioner
    )

    active_jobs: dict[
        str,
        ProvisioningJob
    ] | None = None

    provision_lock: (
        asyncio.Lock | None
    ) = None

    def __post_init__(
        self,
    ) -> None:
        if self.active_jobs is None:
            self.active_jobs = {}

        if self.provision_lock is None:
            self.provision_lock = (
                asyncio.Lock()
            )

    =================================================
    # PROVISIONING OPERATIONS
    =================================================

    async def provision_organization(
        self,
        request: (
            ProvisionOrganizationRequest
        ),
    ) -> (
        ProvisionOrganizationResponse
    ):
        logger.info(
            "org_provisioner_started",
            extra={
                "organization_slug": (
                    request.organization_slug
                ),
            },
        )

        async with (
            self.provision_lock
        ):
            validation_result = (
                await self.organization_provisioner.validate_request(
                    request,
                )
            )

            if not validation_result[
                "valid"
            ]:
                raise ValueError(
                    (
                        "organization_provision_validation_failed:"
                        f"{validation_result['errors']}"
                    )
                )

            existing = (
                await self.organization_manager.get_organization_by_slug(
                    request.organization_slug,
                )
            )

            if existing is not None:
                raise ValueError(
                    (
                        "organization_slug_already_exists:"
                        f"{request.organization_slug}"
                    )
                )

            job = (
                ProvisioningJob(
                    job_id=(
                        f"job-"
                        f"{request.organization_slug}"
                    ),
                    organization_slug=(
                        request.organization_slug
                    ),
                    status=(
                        ProvisioningJobStatus.RUNNING
                    ),
                    started_at=(
                        datetime.now(
                            UTC,
                        )
                    ),
                    completed_at=None,
                    error_message=None,
                    metadata={
                        "owner_user_id": (
                            request.owner_user_id
                        ),
                        "region": (
                            request.region
                        ),
                    },
                )
            )

            self.active_jobs[
                job.job_id
            ] = job

            try:
                response = (
                    await self.organization_provisioner.provision(
                        request,
                    )
                )

                await self.organization_manager.create_organization(
                    response.organization,
                )

                job.status = (
                    ProvisioningJobStatus.COMPLETED
                )

                job.completed_at = (
                    datetime.now(
                        UTC,
                    )
                )

                logger.info(
                    "org_provisioner_completed",
                    extra={
                        "organization_id": (
                            response.organization.organization_id
                        ),
                        "tenant_id": (
                            response.tenant.tenant_id
                        ),
                    },
                )

                return response

            except Exception as exception:
                job.status = (
                    ProvisioningJobStatus.FAILED
                )

                job.error_message = str(
                    exception,
                )

                job.completed_at = (
                    datetime.now(
                        UTC,
                    )
                )

                logger.exception(
                    "org_provisioner_failed",
                    extra={
                        "organization_slug": (
                            request.organization_slug
                        ),
                    },
                )

                raise

    =================================================
    # ORGANIZATION OPERATIONS
    =================================================

    async def suspend_organization(
        self,
        organization_id: str,
    ) -> Organization:
        logger.info(
            "org_provisioner_suspend_started",
            extra={
                "organization_id": (
                    organization_id
                ),
            },
        )

        organization = (
            await self.organization_manager.suspend_organization(
                organization_id,
            )
        )

        logger.info(
            "org_provisioner_suspend_completed",
            extra={
                "organization": (
                    organization.snapshot()
                ),
            },
        )

        return organization

    async def activate_organization(
        self,
        organization_id: str,
    ) -> Organization:
        logger.info(
            "org_provisioner_activate_started",
            extra={
                "organization_id": (
                    organization_id
                ),
            },
        )

        organization = (
            await self.organization_manager.activate_organization(
                organization_id,
            )
        )

        logger.info(
            "org_provisioner_activate_completed",
            extra={
                "organization": (
                    organization.snapshot()
                ),
            },
        )

        return organization

    async def archive_organization(
        self,
        organization_id: str,
    ) -> Organization:
        logger.info(
            "org_provisioner_archive_started",
            extra={
                "organization_id": (
                    organization_id
                ),
            },
        )

        organization = (
            await self.organization_manager.archive_organization(
                organization_id,
            )
        )

        logger.info(
            "org_provisioner_archive_completed",
            extra={
                "organization": (
                    organization.snapshot()
                ),
            },
        )

        return organization

    =================================================
    # TENANT OPERATIONS
    =================================================

    async def organization_tenants(
        self,
        organization_id: str,
        tenants: list[Tenant],
    ) -> list[Tenant]:
        return [
            tenant
            for tenant in tenants
            if (
                tenant.organization_id
                == organization_id
            )
        ]

    async def active_organizations(
        self,
    ) -> list[Organization]:
        return (
            await self.organization_manager.organizations_by_status(
                OrganizationStatus.ACTIVE,
            )
        )

    =================================================
    # JOB OPERATIONS
    =================================================

    async def get_job(
        self,
        job_id: str,
    ) -> (
        ProvisioningJob | None
    ):
        return (
            self.active_jobs.get(
                job_id,
            )
        )

    async def list_jobs(
        self,
    ) -> list[ProvisioningJob]:
        return sorted(
            self.active_jobs.values(),
            key=lambda job: (
                job.started_at
            ),
            reverse=True,
        )

    async def cleanup_completed_jobs(
        self,
    ) -> int:
        removed = 0

        completed_jobs = [
            job_id
            for (
                job_id,
                job,
            ) in (
                self.active_jobs.items()
            )
            if (
                job.status
                in [
                    ProvisioningJobStatus.COMPLETED,
                    ProvisioningJobStatus.FAILED,
                ]
            )
        ]

        for job_id in (
            completed_jobs
        ):
            del self.active_jobs[
                job_id
            ]

            removed += 1

        logger.info(
            "org_provisioner_cleanup_completed",
            extra={
                "removed_jobs": (
                    removed
                ),
            },
        )

        return removed

    =================================================
    # METRICS
    =================================================

    async def metrics(
        self,
    ) -> dict[str, Any]:
        running_jobs = len(
            [
                job
                for job in (
                    self.active_jobs.values()
                )
                if (
                    job.status
                    == ProvisioningJobStatus.RUNNING
                )
            ]
        )

        completed_jobs = len(
            [
                job
                for job in (
                    self.active_jobs.values()
                )
                if (
                    job.status
                    == ProvisioningJobStatus.COMPLETED
                )
            ]
        )

        failed_jobs = len(
            [
                job
                for job in (
                    self.active_jobs.values()
                )
                if (
                    job.status
                    == ProvisioningJobStatus.FAILED
                )
            ]
        )

        return {
            "active_job_count": len(
                self.active_jobs,
            ),
            "running_jobs": (
                running_jobs
            ),
            "completed_jobs": (
                completed_jobs
            ),
            "failed_jobs": (
                failed_jobs
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        metrics = (
            await self.metrics()
        )

        return {
            "service": (
                "org_provisioner"
            ),
            "metrics": metrics,
            "active_job_ids": list(
                self.active_jobs.keys()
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


def create_org_provisioner(
    organization_manager: (
        OrganizationManager
    ),
    organization_provisioner: (
        OrganizationProvisioner
    ),
) -> OrgProvisioner:
    return OrgProvisioner(
        organization_manager=(
            organization_manager
        ),
        organization_provisioner=(
            organization_provisioner
        ),
    )