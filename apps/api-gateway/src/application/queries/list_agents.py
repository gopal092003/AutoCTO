"""
=========================================================
List Agents Query
=========================================================
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from autocto_api_gateway.src.domain.agent.Agent import (
    Agent,
)
from autocto_api_gateway.src.domain.agent.AgentService import (
    AgentService,
)


@dataclass(slots=True, frozen=True)
class ListAgentsQuery:
    """
    =====================================================
    List Agents Query DTO
    =====================================================
    """

    workflow_id: str | None = None

    created_by_id: str | None = None

    status: str | None = None

    provider: str | None = None

    tag: str | None = None

    include_tools: bool = True

    include_metadata: bool = False

    limit: int = 50

    offset: int = 0


@dataclass(slots=True)
class AgentSummary:
    """
    =====================================================
    Agent Summary DTO
    =====================================================
    """

    id: str

    workflow_id: str | None

    created_by_id: str

    name: str

    description: str | None

    role: str

    provider: str

    model: str

    status: str

    tags: list[str]

    tools: list[dict[str, Any]]

    metadata: dict[str, Any]

    created_at: str

    updated_at: str


@dataclass(slots=True)
class ListAgentsResponse:
    """
    =====================================================
    List Agents Response DTO
    =====================================================
    """

    items: list[AgentSummary]

    total: int

    limit: int

    offset: int

    has_more: bool


class ListAgentsQueryHandler:
    """
    =====================================================
    List Agents Query Handler
    =====================================================
    """

    def __init__(
        self,
        agent_service: AgentService,
    ) -> None:
        self._agent_service = (
            agent_service
        )

    """
    =====================================================
    Execute
    =====================================================
    """

    async def execute(
        self,
        query: ListAgentsQuery,
    ) -> ListAgentsResponse:
        """
        Execute list agents query.
        """

        self._validate(query)

        agents = await self._load_agents(
            query
        )

        filtered_agents = (
            self._apply_filters(
                agents,
                query,
            )
        )

        total = len(
            filtered_agents
        )

        paginated_agents = (
            filtered_agents[
                query.offset :
                query.offset
                + query.limit
            ]
        )

        items = [
            self._build_summary(
                agent,
                include_tools=(
                    query.include_tools
                ),
                include_metadata=(
                    query.include_metadata
                ),
            )
            for agent in paginated_agents
        ]

        return ListAgentsResponse(
            items=items,
            total=total,
            limit=query.limit,
            offset=query.offset,
            has_more=(
                query.offset
                + query.limit
                < total
            ),
        )

    """
    =====================================================
    Validation
    =====================================================
    """

    def _validate(
        self,
        query: ListAgentsQuery,
    ) -> None:
        """
        Validate query payload.
        """

        if query.limit <= 0:
            raise ValueError(
                "Limit must be greater than zero"
            )

        if query.limit > 500:
            raise ValueError(
                "Limit cannot exceed 500"
            )

        if query.offset < 0:
            raise ValueError(
                "Offset cannot be negative"
            )

    """
    =====================================================
    Agent Loading
    =====================================================
    """

    async def _load_agents(
        self,
        query: ListAgentsQuery,
    ) -> list[Agent]:
        """
        Load agents based on primary filter.
        """

        if query.workflow_id:
            return list(
                await self._agent_service.list_agents_by_workflow(
                    query.workflow_id
                )
            )

        if query.created_by_id:
            return list(
                await self._agent_service.list_agents_by_creator(
                    query.created_by_id
                )
            )

        if query.status:
            return list(
                await self._agent_service.list_agents_by_status(
                    query.status
                )
            )

        raise ValueError(
            "At least one primary filter is required "
            "(workflow_id, created_by_id, or status)"
        )

    """
    =====================================================
    Filtering
    =====================================================
    """

    def _apply_filters(
        self,
        agents: list[Agent],
        query: ListAgentsQuery,
    ) -> list[Agent]:
        """
        Apply secondary filters.
        """

        filtered = agents

        if query.provider:
            provider = (
                query.provider
                .strip()
                .lower()
            )

            filtered = [
                agent
                for agent in filtered
                if (
                    agent.provider.value
                    == provider
                )
            ]

        if query.tag:
            normalized_tag = (
                query.tag
                .strip()
                .lower()
            )

            filtered = [
                agent
                for agent in filtered
                if (
                    normalized_tag
                    in agent.tags
                )
            ]

        return filtered

    """
    =====================================================
    DTO Mapping
    =====================================================
    """

    def _build_summary(
        self,
        agent: Agent,
        *,
        include_tools: bool,
        include_metadata: bool,
    ) -> AgentSummary:
        """
        Build response DTO.
        """

        tools: list[
            dict[str, Any]
        ] = []

        if include_tools:
            tools = [
                {
                    "name": (
                        tool.name
                    ),
                    "description": (
                        tool.description
                    ),
                    "enabled": (
                        tool.enabled
                    ),
                    "permissions": (
                        tool.permissions
                    ),
                }
                for tool in agent.tools
            ]

        metadata = (
            agent.metadata
            if include_metadata
            else {}
        )

        return AgentSummary(
            id=agent.id,
            workflow_id=(
                agent.workflow_id
            ),
            created_by_id=(
                agent.created_by_id
            ),
            name=agent.name,
            description=(
                agent.description
            ),
            role=agent.role,
            provider=(
                agent.provider.value
            ),
            model=agent.model,
            status=(
                agent.status.value
            ),
            tags=agent.tags,
            tools=tools,
            metadata=metadata,
            created_at=(
                agent.created_at.isoformat()
            ),
            updated_at=(
                agent.updated_at.isoformat()
            ),
        )