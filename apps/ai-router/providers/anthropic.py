from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import StrEnum
from typing import Any

import httpx
import orjson
from tenacity import AsyncRetrying
from tenacity import retry_if_exception_type
from tenacity import stop_after_attempt
from tenacity import wait_exponential

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# CONSTANTS
=====================================================

ANTHROPIC_API_BASE_URL = "https://api.anthropic.com/v1/messages"

DEFAULT_TIMEOUT_SECONDS = 120

DEFAULT_MAX_TOKENS = 4096

=====================================================
# MODEL ENUM
=====================================================


class AnthropicModel(StrEnum):
    CLAUDE_3_OPUS = "claude-3-opus-20240229"

    CLAUDE_3_SONNET = "claude-3-7-sonnet-20250219"

    CLAUDE_3_HAIKU = "claude-3-haiku-20240307"


=====================================================
# EXCEPTIONS
=====================================================


class AnthropicProviderError(Exception):
    pass


class AnthropicAuthenticationError(AnthropicProviderError):
    pass


class AnthropicRateLimitError(AnthropicProviderError):
    pass


class AnthropicRequestError(AnthropicProviderError):
    pass


=====================================================
# REQUEST MODELS
=====================================================


@dataclass(slots=True)
class AnthropicMessage:
    role: str
    content: str

    def serialize_message(
        self,
    ) -> dict[str, Any]:
        return {
            "role": self.role,
            "content": self.content,
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "role": self.role,
            "content_length": len(self.content),
        }


@dataclass(slots=True)
class AnthropicRequest:
    model: AnthropicModel
    system_prompt: str
    messages: list[AnthropicMessage]
    max_tokens: int = DEFAULT_MAX_TOKENS
    temperature: float = 0.2
    top_p: float = 1.0
    stream: bool = False

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "model": self.model.value,
            "system": self.system_prompt,
            "messages": [
                message.serialize_message()
                for message in self.messages
            ],
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "top_p": self.top_p,
            "stream": self.stream,
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "model": self.model.value,
            "message_count": len(self.messages),
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "stream": self.stream,
        }


=====================================================
# RESPONSE MODELS
=====================================================


@dataclass(slots=True)
class AnthropicUsage:
    input_tokens: int
    output_tokens: int

    def serialize_usage(
        self,
    ) -> dict[str, Any]:
        return {
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "total_tokens": (
                self.input_tokens +
                self.output_tokens
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return self.serialize_usage()


@dataclass(slots=True)
class AnthropicResponse:
    model: str
    content: str
    stop_reason: str | None
    usage: AnthropicUsage
    created_at: datetime

    def serialize_response(
        self,
    ) -> dict[str, Any]:
        return {
            "model": self.model,
            "content": self.content,
            "stop_reason": self.stop_reason,
            "usage": self.usage.serialize_usage(),
            "created_at": self.created_at.isoformat(),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "model": self.model,
            "content_length": len(self.content),
            "stop_reason": self.stop_reason,
            "usage": self.usage.snapshot(),
            "created_at": self.created_at.isoformat(),
        }


=====================================================
# PROVIDER
=====================================================


@dataclass(slots=True)
class AnthropicProvider:
    api_key: str
    timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS

    _client: httpx.AsyncClient | None = None

    async def startup(
        self,
    ) -> None:
        logger.info(
            "starting_anthropic_provider",
            extra={
                "timeout_seconds": self.timeout_seconds,
            },
        )

        self._client = httpx.AsyncClient(
            timeout=self.timeout_seconds,
            headers={
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
        )

    async def shutdown(
        self,
    ) -> None:
        logger.info(
            "shutting_down_anthropic_provider",
        )

        if self._client is not None:
            await self._client.aclose()

    async def generate(
        self,
        request: AnthropicRequest,
    ) -> AnthropicResponse:
        logger.info(
            "anthropic_generation_started",
            extra={
                "request": request.snapshot(),
            },
        )

        response_payload = await self._execute_request(
            request=request,
        )

        response = self._build_response(
            response_payload=response_payload,
        )

        logger.info(
            "anthropic_generation_completed",
            extra={
                "response": response.snapshot(),
            },
        )

        return response

    async def stream(
        self,
        request: AnthropicRequest,
    ) -> Any:
        if self._client is None:
            raise AnthropicProviderError(
                "Anthropic client not initialized",
            )

        payload = request.serialize_request()

        payload["stream"] = True

        logger.info(
            "anthropic_stream_started",
            extra={
                "request": request.snapshot(),
            },
        )

        async with self._client.stream(
            method="POST",
            url=ANTHROPIC_API_BASE_URL,
            content=orjson.dumps(payload),
        ) as response:
            await self._raise_for_status(
                response=response,
            )

            async for line in response.aiter_lines():
                if not line:
                    continue

                yield line

    async def healthcheck(
        self,
    ) -> bool:
        try:
            test_request = AnthropicRequest(
                model=AnthropicModel.CLAUDE_3_HAIKU,
                system_prompt="healthcheck",
                messages=[
                    AnthropicMessage(
                        role="user",
                        content="ping",
                    ),
                ],
                max_tokens=8,
            )

            await self.generate(
                request=test_request,
            )

            return True

        except Exception:
            logger.exception(
                "anthropic_healthcheck_failed",
            )

            return False

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "provider": "anthropic",
            "timeout_seconds": self.timeout_seconds,
            "client_initialized": self._client is not None,
            "timestamp_utc": datetime.now(
                UTC,
            ).isoformat(),
        }

    async def _execute_request(
        self,
        request: AnthropicRequest,
    ) -> dict[str, Any]:
        if self._client is None:
            raise AnthropicProviderError(
                "Anthropic client not initialized",
            )

        payload = request.serialize_request()

        async for attempt in AsyncRetrying(
            stop=stop_after_attempt(3),
            wait=wait_exponential(
                multiplier=1,
                min=1,
                max=10,
            ),
            retry=retry_if_exception_type(
                (
                    httpx.TimeoutException,
                    httpx.NetworkError,
                    AnthropicRateLimitError,
                ),
            ),
            reraise=True,
        ):
            with attempt:
                logger.info(
                    "anthropic_request_attempt",
                    extra={
                        "attempt": attempt.retry_state.attempt_number,
                        "model": request.model.value,
                    },
                )

                response = await self._client.post(
                    url=ANTHROPIC_API_BASE_URL,
                    content=orjson.dumps(payload),
                )

                await self._raise_for_status(
                    response=response,
                )

                return response.json()

        raise AnthropicRequestError(
            "Anthropic request failed after retries",
        )

    async def _raise_for_status(
        self,
        response: httpx.Response,
    ) -> None:
        if response.status_code < 400:
            return

        logger.error(
            "anthropic_api_error",
            extra={
                "status_code": response.status_code,
                "response_text": response.text,
            },
        )

        if response.status_code == 401:
            raise AnthropicAuthenticationError(
                "Invalid Anthropic API key",
            )

        if response.status_code == 429:
            raise AnthropicRateLimitError(
                "Anthropic rate limit exceeded",
            )

        raise AnthropicRequestError(
            f"Anthropic request failed: {response.status_code}",
        )

    def _build_response(
        self,
        response_payload: dict[str, Any],
    ) -> AnthropicResponse:
        content_blocks = response_payload.get(
            "content",
            [],
        )

        generated_content = "\n".join(
            block.get("text", "")
            for block in content_blocks
            if block.get("type") == "text"
        )

        usage_payload = response_payload.get(
            "usage",
            {},
        )

        usage = AnthropicUsage(
            input_tokens=usage_payload.get(
                "input_tokens",
                0,
            ),
            output_tokens=usage_payload.get(
                "output_tokens",
                0,
            ),
        )

        return AnthropicResponse(
            model=response_payload.get(
                "model",
                "unknown",
            ),
            content=generated_content,
            stop_reason=response_payload.get(
                "stop_reason",
            ),
            usage=usage,
            created_at=datetime.now(
                UTC,
            ),
        )


=====================================================
# FACTORY
=====================================================


def create_anthropic_provider(
    api_key: str,
    timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS,
) -> AnthropicProvider:
    return AnthropicProvider(
        api_key=api_key,
        timeout_seconds=timeout_seconds,
    )


=====================================================
# DEVELOPMENT ENTRYPOINT
=====================================================


async def _example() -> None:
    provider = create_anthropic_provider(
        api_key="demo-key",
    )

    await provider.startup()

    request = AnthropicRequest(
        model=AnthropicModel.CLAUDE_3_HAIKU,
        system_prompt=(
            "You are the AutoCTO routing system."
        ),
        messages=[
            AnthropicMessage(
                role="user",
                content="Explain orchestration engines.",
            ),
        ],
    )

    try:
        response = await provider.generate(
            request=request,
        )

        print(
            response.serialize_response(),
        )

    finally:
        await provider.shutdown()


if __name__ == "__main__":
    asyncio.run(
        _example(),
    )