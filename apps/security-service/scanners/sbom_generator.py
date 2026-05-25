from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import hashlib
import json
import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import StrEnum
from pathlib import Path
from typing import Any

=====================================================
# THIRD PARTY IMPORTS
=====================================================

import aiofiles

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# ENUMS
=====================================================


class SBOMFormat(StrEnum):
    CYCLONEDX = "cyclonedx"

    SPDX = "spdx"

    AUTOCTO = "autocto"


class ComponentType(StrEnum):
    LIBRARY = "library"

    APPLICATION = "application"

    CONTAINER = "container"

    FRAMEWORK = "framework"

    OPERATING_SYSTEM = (
        "operating-system"
    )


=====================================================
# SBOM COMPONENT
=====================================================


@dataclass(slots=True)
class SBOMComponent:
    name: str
    version: str
    component_type: ComponentType
    package_manager: str
    license_name: str | None
    purl: str
    checksum_sha256: str
    dependencies: list[str]

    def serialize_component(
        self,
    ) -> dict[str, Any]:
        return {
            "name": self.name,
            "version": self.version,
            "component_type": (
                self.component_type.value
            ),
            "package_manager": (
                self.package_manager
            ),
            "license_name": (
                self.license_name
            ),
            "purl": self.purl,
            "checksum_sha256": (
                self.checksum_sha256
            ),
            "dependencies": (
                self.dependencies
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "name": self.name,
            "version": self.version,
            "component_type": (
                self.component_type.value
            ),
        }


=====================================================
# SBOM REQUEST
=====================================================


@dataclass(slots=True)
class SBOMGenerationRequest:
    repository_path: str
    output_format: SBOMFormat = (
        SBOMFormat.CYCLONEDX
    )
    include_dev_dependencies: (
        bool
    ) = True
    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "repository_path": (
                self.repository_path
            ),
            "output_format": (
                self.output_format.value
            ),
            "include_dev_dependencies": (
                self.include_dev_dependencies
            ),
            "metadata": (
                self.metadata or {}
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return self.serialize_request()


=====================================================
# SBOM RESULT
=====================================================


@dataclass(slots=True)
class SBOMGenerationResult:
    repository_path: str
    output_format: SBOMFormat
    component_count: int
    generated_document: dict[
        str,
        Any
    ]
    generated_at: datetime

    def serialize_result(
        self,
    ) -> dict[str, Any]:
        return {
            "repository_path": (
                self.repository_path
            ),
            "output_format": (
                self.output_format.value
            ),
            "component_count": (
                self.component_count
            ),
            "generated_document": (
                self.generated_document
            ),
            "generated_at": (
                self.generated_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "repository_path": (
                self.repository_path
            ),
            "output_format": (
                self.output_format.value
            ),
            "component_count": (
                self.component_count
            ),
        }


=====================================================
# SBOM GENERATOR
=====================================================


@dataclass(slots=True)
class SBOMGenerator:
    supported_package_managers: (
        list[str]
    )

    async def generate_sbom(
        self,
        request: SBOMGenerationRequest,
    ) -> SBOMGenerationResult:
        logger.info(
            "sbom_generation_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        repository_path = Path(
            request.repository_path,
        )

        components = (
            await self._discover_components(
                repository_path=(
                    repository_path
                ),
            )
        )

        generated_document = (
            await self._build_document(
                repository_path=(
                    repository_path
                ),
                components=components,
                output_format=(
                    request.output_format
                ),
            )
        )

        result = SBOMGenerationResult(
            repository_path=(
                request.repository_path
            ),
            output_format=(
                request.output_format
            ),
            component_count=len(
                components,
            ),
            generated_document=(
                generated_document
            ),
            generated_at=datetime.now(
                UTC,
            ),
        )

        logger.info(
            "sbom_generation_completed",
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
            "generator": (
                "sbom_generator"
            ),
            "supported_package_managers": (
                self.supported_package_managers
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    async def _discover_components(
        self,
        repository_path: Path,
    ) -> list[SBOMComponent]:
        components: list[
            SBOMComponent
        ] = []

        python_components = (
            await self._load_python_components(
                repository_path=(
                    repository_path
                ),
            )
        )

        node_components = (
            await self._load_node_components(
                repository_path=(
                    repository_path
                ),
            )
        )

        components.extend(
            python_components,
        )

        components.extend(
            node_components,
        )

        return components

    async def _load_python_components(
        self,
        repository_path: Path,
    ) -> list[SBOMComponent]:
        requirements_file = (
            repository_path /
            "requirements.txt"
        )

        if not requirements_file.exists():
            return []

        async with aiofiles.open(
            requirements_file,
            mode="r",
        ) as file_handle:
            lines = (
                await file_handle.readlines()
            )

        components: list[
            SBOMComponent
        ] = []

        for line in lines:
            cleaned = line.strip()

            if (
                not cleaned or
                cleaned.startswith("#")
            ):
                continue

            if "==" not in cleaned:
                continue

            (
                package_name,
                version,
            ) = cleaned.split(
                "==",
                maxsplit=1,
            )

            checksum = (
                await self._generate_checksum(
                    value=cleaned,
                )
            )

            component = SBOMComponent(
                name=package_name,
                version=version,
                component_type=(
                    ComponentType.LIBRARY
                ),
                package_manager="pip",
                license_name="unknown",
                purl=(
                    f"pkg:pypi/"
                    f"{package_name}@{version}"
                ),
                checksum_sha256=(
                    checksum
                ),
                dependencies=[],
            )

            components.append(
                component,
            )

        return components

    async def _load_node_components(
        self,
        repository_path: Path,
    ) -> list[SBOMComponent]:
        package_file = (
            repository_path /
            "package.json"
        )

        if not package_file.exists():
            return []

        async with aiofiles.open(
            package_file,
            mode="r",
        ) as file_handle:
            content = (
                await file_handle.read()
            )

        payload = json.loads(
            content,
        )

        dependencies = payload.get(
            "dependencies",
            {},
        )

        components: list[
            SBOMComponent
        ] = []

        for (
            package_name,
            version,
        ) in dependencies.items():
            checksum = (
                await self._generate_checksum(
                    value=(
                        f"{package_name}"
                        f"{version}"
                    ),
                )
            )

            component = SBOMComponent(
                name=package_name,
                version=version,
                component_type=(
                    ComponentType.LIBRARY
                ),
                package_manager="npm",
                license_name="unknown",
                purl=(
                    f"pkg:npm/"
                    f"{package_name}@{version}"
                ),
                checksum_sha256=(
                    checksum
                ),
                dependencies=[],
            )

            components.append(
                component,
            )

        return components

    async def _build_document(
        self,
        repository_path: Path,
        components: list[
            SBOMComponent
        ],
        output_format: SBOMFormat,
    ) -> dict[str, Any]:
        if (
            output_format ==
            SBOMFormat.CYCLONEDX
        ):
            return (
                await self._build_cyclonedx_document(
                    repository_path=(
                        repository_path
                    ),
                    components=components,
                )
            )

        if (
            output_format ==
            SBOMFormat.SPDX
        ):
            return (
                await self._build_spdx_document(
                    repository_path=(
                        repository_path
                    ),
                    components=components,
                )
            )

        return (
            await self._build_autocto_document(
                repository_path=(
                    repository_path
                ),
                components=components,
            )
        )

    async def _build_cyclonedx_document(
        self,
        repository_path: Path,
        components: list[
            SBOMComponent
        ],
    ) -> dict[str, Any]:
        return {
            "bomFormat": "CycloneDX",
            "specVersion": "1.5",
            "serialNumber": (
                f"urn:uuid:"
                f"{await self._generate_checksum(str(repository_path))}"
            ),
            "version": 1,
            "metadata": {
                "timestamp": (
                    datetime.now(
                        UTC,
                    ).isoformat()
                ),
                "component": {
                    "name": (
                        repository_path.name
                    ),
                    "type": "application",
                },
            },
            "components": [
                component.serialize_component()
                for component in components
            ],
        }

    async def _build_spdx_document(
        self,
        repository_path: Path,
        components: list[
            SBOMComponent
        ],
    ) -> dict[str, Any]:
        return {
            "spdxVersion": "SPDX-2.3",
            "dataLicense": (
                "CC0-1.0"
            ),
            "SPDXID": (
                "SPDXRef-DOCUMENT"
            ),
            "name": (
                repository_path.name
            ),
            "documentNamespace": (
                f"https://autocto.dev/spdx/"
                f"{repository_path.name}"
            ),
            "creationInfo": {
                "created": (
                    datetime.now(
                        UTC,
                    ).isoformat()
                ),
                "creators": [
                    "Tool: AutoCTO-SBOMGenerator",
                ],
            },
            "packages": [
                component.serialize_component()
                for component in components
            ],
        }

    async def _build_autocto_document(
        self,
        repository_path: Path,
        components: list[
            SBOMComponent
        ],
    ) -> dict[str, Any]:
        return {
            "schema": (
                "autocto.sbom.v1"
            ),
            "repository": (
                repository_path.name
            ),
            "generated_at": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
            "component_count": len(
                components,
            ),
            "components": [
                component.serialize_component()
                for component in components
            ],
        }

    async def _generate_checksum(
        self,
        value: str,
    ) -> str:
        def _execute() -> str:
            return hashlib.sha256(
                value.encode(
                    "utf-8",
                ),
            ).hexdigest()

        return await asyncio.to_thread(
            _execute,
        )


=====================================================
# FACTORY
=====================================================


def create_sbom_generator(
) -> SBOMGenerator:
    return SBOMGenerator(
        supported_package_managers=[
            "pip",
            "poetry",
            "npm",
            "pnpm",
            "yarn",
        ],
    )