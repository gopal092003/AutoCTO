"""
=========================================================
AutoCTO Agent Domain Entity
=========================================================
"""

from __future__ import annotations

from dataclasses import dataclass
from dataclasses import field
from datetime import UTC
from datetime import datetime
from enum import StrEnum
from typing import Any
from uuid import uuid4


class AgentStatus(StrEnum):
    """
    =====================================================
    Agent Status
    =====================================================
    """

    IDLE = "IDLE"

    RUNNING = "RUNNING"

    PAUSED = "PAUSED"

    DISABLED = "DISABLED"

    ERROR = "ERROR"


class AgentProvider(StrEnum):
    """
    =====================================================
    Supported AI Providers
    =====================================================
    """

    OPENAI = "openai"

    ANTHROPIC = "anthropic"

    GOOGLE = "google"

    MISTRAL = "mistral"

    OLLAMA = "ollama"


@dataclass(slots=True)
class AgentTool:
    """
    =====================================================
    Agent Tool Definition
    =====================================================
    """

    name: str

    description: str

    enabled: bool = True

    permissions: list[str] = field(
        default_factory=list
    )

    configuration: dict[str, Any] = field(
        default_factory=dict
    )


@dataclass(slots=True)
class AgentConfiguration:
    """
    =====================================================
    Agent Runtime Configuration
    =====================================================
    """

    temperature: float = 0.2

    max_tokens: int = 4096

    top_p: float = 1.0

    streaming: bool = True

    retries: int = 3

    timeout_ms: int = 30000

    memory_enabled: bool = True

    system_prompt: str | None = None

    metadata: dict[str, Any] = field(
        default_factory=dict
    )


@dataclass(slots=True)
class Agent:
    """
    =====================================================
    Agent Aggregate Root
    =====================================================
    """

    id: str

    created_by_id: str

    name: str

    role: str

    provider: AgentProvider

    model: str

    workflow_id: str | None = None

    description: str | None = None

    status: AgentStatus = (
        AgentStatus.IDLE
    )

    configuration: AgentConfiguration = (
        field(
            default_factory=AgentConfiguration
        )
    )

    tools: list[AgentTool] = field(
        default_factory=list
    )

    tags: list[str] = field(
        default_factory=list
    )

    metadata: dict[str, Any] = field(
        default_factory=dict
    )

    created_at: datetime = field(
        default_factory=lambda: datetime.now(
            UTC
        )
    )

    updated_at: datetime = field(
        default_factory=lambda: datetime.now(
            UTC
        )
    )

    """
    =====================================================
    Factory
    =====================================================
    """

    @classmethod
    def create(
        cls,
        *,
        created_by_id: str,
        name: str,
        role: str,
        provider: AgentProvider,
        model: str,
        workflow_id: str | None = None,
        description: str | None = None,
        configuration: (
            AgentConfiguration | None
        ) = None,
    ) -> "Agent":
        """
        Create a new agent.
        """

        now = datetime.now(UTC)

        return cls(
            id=str(uuid4()),
            created_by_id=created_by_id,
            workflow_id=workflow_id,
            name=name.strip(),
            role=role.strip(),
            provider=provider,
            model=model.strip(),
            description=description,
            configuration=configuration
            or AgentConfiguration(),
            status=AgentStatus.IDLE,
            created_at=now,
            updated_at=now,
        )

    """
    =====================================================
    Runtime Lifecycle
    =====================================================
    """

    def start(self) -> None:
        """
        Start agent execution.
        """

        if (
            self.status
            == AgentStatus.DISABLED
        ):
            raise ValueError(
                "Disabled agent cannot start"
            )

        self.status = (
            AgentStatus.RUNNING
        )

        self.touch()

    def pause(self) -> None:
        """
        Pause running agent.
        """

        if (
            self.status
            != AgentStatus.RUNNING
        ):
            raise ValueError(
                "Only running agents can be paused"
            )

        self.status = (
            AgentStatus.PAUSED
        )

        self.touch()

    def resume(self) -> None:
        """
        Resume paused agent.
        """

        if (
            self.status
            != AgentStatus.PAUSED
        ):
            raise ValueError(
                "Only paused agents can resume"
            )

        self.status = (
            AgentStatus.RUNNING
        )

        self.touch()

    def stop(self) -> None:
        """
        Stop agent execution.
        """

        self.status = (
            AgentStatus.IDLE
        )

        self.touch()

    def disable(self) -> None:
        """
        Disable agent.
        """

        self.status = (
            AgentStatus.DISABLED
        )

        self.touch()

    def mark_error(
        self,
        reason: str | None = None,
    ) -> None:
        """
        Mark agent as errored.
        """

        self.status = (
            AgentStatus.ERROR
        )

        if reason:
            self.metadata[
                "last_error"
            ] = reason

        self.touch()

    """
    =====================================================
    Tool Management
    =====================================================
    """

    def add_tool(
        self,
        tool: AgentTool,
    ) -> None:
        """
        Register tool.
        """

        exists = any(
            item.name == tool.name
            for item in self.tools
        )

        if exists:
            raise ValueError(
                f"Tool '{tool.name}' already exists"
            )

        self.tools.append(tool)

        self.touch()

    def remove_tool(
        self,
        name: str,
    ) -> None:
        """
        Remove tool.
        """

        self.tools = [
            tool
            for tool in self.tools
            if tool.name != name
        ]

        self.touch()

    def enable_tool(
        self,
        name: str,
    ) -> None:
        """
        Enable tool.
        """

        tool = self.get_tool(name)

        tool.enabled = True

        self.touch()

    def disable_tool(
        self,
        name: str,
    ) -> None:
        """
        Disable tool.
        """

        tool = self.get_tool(name)

        tool.enabled = False

        self.touch()

    def get_tool(
        self,
        name: str,
    ) -> AgentTool:
        """
        Find tool by name.
        """

        for tool in self.tools:
            if tool.name == name:
                return tool

        raise ValueError(
            f"Tool '{name}' not found"
        )

    """
    =====================================================
    Configuration
    =====================================================
    """

    def update_configuration(
        self,
        **kwargs: Any,
    ) -> None:
        """
        Update runtime configuration.
        """

        for (
            key,
            value,
        ) in kwargs.items():
            if hasattr(
                self.configuration,
                key,
            ):
                setattr(
                    self.configuration,
                    key,
                    value,
                )

        self.touch()

    """
    =====================================================
    Metadata / Tags
    =====================================================
    """

    def add_tag(
        self,
        tag: str,
    ) -> None:
        """
        Add tag.
        """

        normalized = (
            tag.strip().lower()
        )

        if (
            normalized
            and normalized
            not in self.tags
        ):
            self.tags.append(
                normalized
            )

            self.touch()

    def remove_tag(
        self,
        tag: str,
    ) -> None:
        """
        Remove tag.
        """

        normalized = (
            tag.strip().lower()
        )

        if normalized in self.tags:
            self.tags.remove(
                normalized
            )

            self.touch()

    def set_metadata(
        self,
        key: str,
        value: Any,
    ) -> None:
        """
        Set metadata value.
        """

        self.metadata[key] = value

        self.touch()

    def remove_metadata(
        self,
        key: str,
    ) -> None:
        """
        Remove metadata value.
        """

        if key in self.metadata:
            del self.metadata[key]

            self.touch()

    """
    =====================================================
    Helpers
    =====================================================
    """

    def touch(self) -> None:
        """
        Update timestamp.
        """

        self.updated_at = (
            datetime.now(UTC)
        )

    @property
    def is_running(self) -> bool:
        return (
            self.status
            == AgentStatus.RUNNING
        )

    @property
    def is_idle(self) -> bool:
        return (
            self.status
            == AgentStatus.IDLE
        )

    @property
    def is_disabled(self) -> bool:
        return (
            self.status
            == AgentStatus.DISABLED
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def to_dict(self) -> dict[str, Any]:
        """
        Serialize agent.
        """

        return {
            "id": self.id,
            "workflow_id": self.workflow_id,
            "created_by_id": (
                self.created_by_id
            ),
            "name": self.name,
            "description": (
                self.description
            ),
            "role": self.role,
            "provider": (
                self.provider.value
            ),
            "model": self.model,
            "status": (
                self.status.value
            ),
            "configuration": {
                "temperature": (
                    self.configuration.temperature
                ),
                "max_tokens": (
                    self.configuration.max_tokens
                ),
                "top_p": (
                    self.configuration.top_p
                ),
                "streaming": (
                    self.configuration.streaming
                ),
                "retries": (
                    self.configuration.retries
                ),
                "timeout_ms": (
                    self.configuration.timeout_ms
                ),
                "memory_enabled": (
                    self.configuration.memory_enabled
                ),
                "system_prompt": (
                    self.configuration.system_prompt
                ),
                "metadata": (
                    self.configuration.metadata
                ),
            },
            "tools": [
                {
                    "name": tool.name,
                    "description": (
                        tool.description
                    ),
                    "enabled": (
                        tool.enabled
                    ),
                    "permissions": (
                        tool.permissions
                    ),
                    "configuration": (
                        tool.configuration
                    ),
                }
                for tool in self.tools
            ],
            "tags": self.tags,
            "metadata": self.metadata,
            "created_at": (
                self.created_at.isoformat()
            ),
            "updated_at": (
                self.updated_at.isoformat()
            ),
        }

    @classmethod
    def from_dict(
        cls,
        data: dict[str, Any],
    ) -> "Agent":
        """
        Deserialize agent.
        """

        configuration = data.get(
            "configuration",
            {},
        )

        return cls(
            id=data["id"],
            workflow_id=data.get(
                "workflow_id"
            ),
            created_by_id=data[
                "created_by_id"
            ],
            name=data["name"],
            description=data.get(
                "description"
            ),
            role=data["role"],
            provider=AgentProvider(
                data["provider"]
            ),
            model=data["model"],
            status=AgentStatus(
                data.get(
                    "status",
                    AgentStatus.IDLE.value,
                )
            ),
            configuration=AgentConfiguration(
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
                metadata=configuration.get(
                    "metadata",
                    {},
                ),
            ),
            tools=[
                AgentTool(
                    name=tool["name"],
                    description=tool.get(
                        "description",
                        "",
                    ),
                    enabled=tool.get(
                        "enabled",
                        True,
                    ),
                    permissions=list(
                        tool.get(
                            "permissions",
                            [],
                        )
                    ),
                    configuration=dict(
                        tool.get(
                            "configuration",
                            {},
                        )
                    ),
                )
                for tool in data.get(
                    "tools",
                    [],
                )
            ],
            tags=list(
                data.get(
                    "tags",
                    [],
                )
            ),
            metadata=dict(
                data.get(
                    "metadata",
                    {},
                )
            ),
            created_at=data.get(
                "created_at",
                datetime.now(UTC),
            ),
            updated_at=data.get(
                "updated_at",
                datetime.now(UTC),
            ),
        )