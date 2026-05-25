"""
=========================================================
AutoCTO Agent Service
=========================================================
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from autocto_api_gateway.src.domain.agent.Agent import (
    Agent,
)
from autocto_api_gateway.src.domain.agent.Agent import (
    AgentConfiguration,
)
from autocto_api_gateway.src.domain.agent.Agent import (
    AgentProvider,
)
from autocto_api_gateway.src.domain.agent.Agent import (
    AgentStatus,
)
from autocto_api_gateway.src.domain.agent.Agent import (
    AgentTool,
)
from autocto_api_gateway.src.domain.agent.AgentRepository import (
    AgentRepository,
)


class AgentService:
    """
    =====================================================
    Agent Application Service
    =====================================================
    """

    def __init__(
        self,
        repository: AgentRepository,
    ) -> None:
        self._repository = repository

    """
    =====================================================
    Create Agent
    =====================================================
    """

    async def create_agent(
        self,
        *,
        created_by_id: str,
        name: str,
        role: str,
        provider: str,
        model: str,
        workflow_id: str | None = None,
        description: str | None = None,
        configuration: (
            dict[str, Any] | None
        ) = None,
    ) -> Agent:
        """
        Create new agent.
        """

        exists = (
            await self._repository.exists_by_name(
                created_by_id,
                name,
            )
        )

        if exists:
            raise ValueError(
                "Agent with this name already exists"
            )

        provider_enum = (
            AgentProvider(
                provider.lower()
            )
        )

        config = (
            self._build_configuration(
                configuration
            )
        )

        agent = Agent.create(
            created_by_id=created_by_id,
            workflow_id=workflow_id,
            name=name,
            role=role,
            provider=provider_enum,
            model=model,
            description=description,
            configuration=config,
        )

        return (
            await self._repository.create(
                agent
            )
        )

    """
    =====================================================
    Get Agent
    =====================================================
    """

    async def get_agent(
        self,
        agent_id: str,
    ) -> Agent:
        """
        Retrieve agent by ID.
        """

        agent = (
            await self._repository.find_by_id(
                agent_id
            )
        )

        if not agent:
            raise ValueError(
                "Agent not found"
            )

        return agent

    """
    =====================================================
    Lists
    =====================================================
    """

    async def list_agents_by_workflow(
        self,
        workflow_id: str,
    ) -> Sequence[Agent]:
        """
        List workflow agents.
        """

        return (
            await self._repository.list_by_workflow(
                workflow_id
            )
        )

    async def list_agents_by_creator(
        self,
        created_by_id: str,
    ) -> Sequence[Agent]:
        """
        List creator agents.
        """

        return (
            await self._repository.list_by_creator(
                created_by_id
            )
        )

    async def list_agents_by_status(
        self,
        status: str,
    ) -> Sequence[Agent]:
        """
        List agents by status.
        """

        status_enum = AgentStatus(
            status.upper()
        )

        return (
            await self._repository.list_by_status(
                status_enum
            )
        )

    """
    =====================================================
    Update Agent
    =====================================================
    """

    async def update_agent(
        self,
        agent_id: str,
        *,
        name: str | None = None,
        description: str | None = None,
        model: str | None = None,
        role: str | None = None,
        configuration: (
            dict[str, Any] | None
        ) = None,
        metadata: (
            dict[str, Any] | None
        ) = None,
    ) -> Agent:
        """
        Update agent properties.
        """

        agent = (
            await self.get_agent(
                agent_id
            )
        )

        if name:
            cleaned = (
                name.strip()
            )

            if not cleaned:
                raise ValueError(
                    "Agent name cannot be empty"
                )

            agent.name = cleaned

        if description is not None:
            agent.description = (
                description.strip()
                if description
                else None
            )

        if model:
            agent.model = (
                model.strip()
            )

        if role:
            agent.role = (
                role.strip()
            )

        if configuration:
            agent.update_configuration(
                **configuration
            )

        if metadata:
            for (
                key,
                value,
            ) in metadata.items():
                agent.set_metadata(
                    key,
                    value,
                )

        agent.touch()

        return (
            await self._repository.update(
                agent
            )
        )

    """
    =====================================================
    Runtime Lifecycle
    =====================================================
    """

    async def start_agent(
        self,
        agent_id: str,
    ) -> Agent:
        """
        Start agent execution.
        """

        agent = (
            await self.get_agent(
                agent_id
            )
        )

        agent.start()

        return (
            await self._repository.update(
                agent
            )
        )

    async def pause_agent(
        self,
        agent_id: str,
    ) -> Agent:
        """
        Pause running agent.
        """

        agent = (
            await self.get_agent(
                agent_id
            )
        )

        agent.pause()

        return (
            await self._repository.update(
                agent
            )
        )

    async def resume_agent(
        self,
        agent_id: str,
    ) -> Agent:
        """
        Resume paused agent.
        """

        agent = (
            await self.get_agent(
                agent_id
            )
        )

        agent.resume()

        return (
            await self._repository.update(
                agent
            )
        )

    async def stop_agent(
        self,
        agent_id: str,
    ) -> Agent:
        """
        Stop agent execution.
        """

        agent = (
            await self.get_agent(
                agent_id
            )
        )

        agent.stop()

        return (
            await self._repository.update(
                agent
            )
        )

    async def disable_agent(
        self,
        agent_id: str,
    ) -> Agent:
        """
        Disable agent.
        """

        agent = (
            await self.get_agent(
                agent_id
            )
        )

        agent.disable()

        return (
            await self._repository.update(
                agent
            )
        )

    async def mark_agent_error(
        self,
        agent_id: str,
        reason: str | None = None,
    ) -> Agent:
        """
        Mark agent as errored.
        """

        agent = (
            await self.get_agent(
                agent_id
            )
        )

        agent.mark_error(reason)

        return (
            await self._repository.update(
                agent
            )
        )

    """
    =====================================================
    Tools
    =====================================================
    """

    async def add_tool(
        self,
        agent_id: str,
        *,
        name: str,
        description: str,
        permissions: (
            list[str] | None
        ) = None,
        configuration: (
            dict[str, Any] | None
        ) = None,
    ) -> Agent:
        """
        Add tool to agent.
        """

        agent = (
            await self.get_agent(
                agent_id
            )
        )

        tool = AgentTool(
            name=name.strip(),
            description=description.strip(),
            permissions=permissions
            or [],
            configuration=configuration
            or {},
        )

        agent.add_tool(tool)

        return (
            await self._repository.update(
                agent
            )
        )

    async def remove_tool(
        self,
        agent_id: str,
        tool_name: str,
    ) -> Agent:
        """
        Remove agent tool.
        """

        agent = (
            await self.get_agent(
                agent_id
            )
        )

        agent.remove_tool(
            tool_name
        )

        return (
            await self._repository.update(
                agent
            )
        )

    async def enable_tool(
        self,
        agent_id: str,
        tool_name: str,
    ) -> Agent:
        """
        Enable tool.
        """

        agent = (
            await self.get_agent(
                agent_id
            )
        )

        agent.enable_tool(
            tool_name
        )

        return (
            await self._repository.update(
                agent
            )
        )

    async def disable_tool(
        self,
        agent_id: str,
        tool_name: str,
    ) -> Agent:
        """
        Disable tool.
        """

        agent = (
            await self.get_agent(
                agent_id
            )
        )

        agent.disable_tool(
            tool_name
        )

        return (
            await self._repository.update(
                agent
            )
        )

    """
    =====================================================
    Tags
    =====================================================
    """

    async def add_tag(
        self,
        agent_id: str,
        tag: str,
    ) -> Agent:
        """
        Add tag.
        """

        agent = (
            await self.get_agent(
                agent_id
            )
        )

        agent.add_tag(tag)

        return (
            await self._repository.update(
                agent
            )
        )

    async def remove_tag(
        self,
        agent_id: str,
        tag: str,
    ) -> Agent:
        """
        Remove tag.
        """

        agent = (
            await self.get_agent(
                agent_id
            )
        )

        agent.remove_tag(tag)

        return (
            await self._repository.update(
                agent
            )
        )

    """
    =====================================================
    Metadata
    =====================================================
    """

    async def set_metadata(
        self,
        agent_id: str,
        key: str,
        value: Any,
    ) -> Agent:
        """
        Set metadata value.
        """

        agent = (
            await self.get_agent(
                agent_id
            )
        )

        agent.set_metadata(
            key,
            value,
        )

        return (
            await self._repository.update(
                agent
            )
        )

    async def remove_metadata(
        self,
        agent_id: str,
        key: str,
    ) -> Agent:
        """
        Remove metadata value.
        """

        agent = (
            await self.get_agent(
                agent_id
            )
        )

        agent.remove_metadata(
            key
        )

        return (
            await self._repository.update(
                agent
            )
        )

    """
    =====================================================
    Delete Agent
    =====================================================
    """

    async def delete_agent(
        self,
        agent_id: str,
    ) -> bool:
        """
        Delete agent.
        """

        agent = (
            await self._repository.find_by_id(
                agent_id
            )
        )

        if not agent:
            raise ValueError(
                "Agent not found"
            )

        return (
            await self._repository.delete(
                agent_id
            )
        )

    """
    =====================================================
    Analytics
    =====================================================
    """

    async def count_agents_by_provider(
        self,
        provider: str,
    ) -> int:
        """
        Count provider agents.
        """

        provider_enum = (
            AgentProvider(
                provider.lower()
            )
        )

        return (
            await self._repository.count_by_provider(
                provider_enum
            )
        )

    """
    =====================================================
    Validation
    =====================================================
    """

    async def validate_agent_name(
        self,
        created_by_id: str,
        name: str,
    ) -> bool:
        """
        Validate agent name uniqueness.
        """

        exists = (
            await self._repository.exists_by_name(
                created_by_id,
                name,
            )
        )

        return not exists

    """
    =====================================================
    Helpers
    =====================================================
    """

    def _build_configuration(
        self,
        configuration: (
            dict[str, Any] | None
        ),
    ) -> AgentConfiguration:
        """
        Build typed configuration.
        """

        if not configuration:
            return AgentConfiguration()

        return AgentConfiguration(
            temperature=configuration.get(
                "temperature",
                0.2,
            ),
            max_tokens=configuration.get(
                "max_tokens",
                4096,
            ),
            top_p=configuration.get(
                "top_p",
                1.0,
            ),
            streaming=configuration.get(
                "streaming",
                True,
            ),
            retries=configuration.get(
                "retries",
                3,
            ),
            timeout_ms=configuration.get(
                "timeout_ms",
                30000,
            ),
            memory_enabled=configuration.get(
                "memory_enabled",
                True,
            ),
            system_prompt=configuration.get(
                "system_prompt"
            ),
            metadata=dict(
                configuration.get(
                    "metadata",
                    {},
                )
            ),
        )