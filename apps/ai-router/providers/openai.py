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
from typing import AsyncGenerator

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

OPENAI_API_BASE_URL = "https://api.openai.com/v1/chat/completions"

DEFAULT_TIMEOUT_SECONDS = 120

DEFAULT_MAX_TOKENS = 4096

=====================================================
# MODEL ENUM
=====================================================


class OpenAIModel(StrEnum):
    GPT_4_1 = "gpt-4.1"

    GPT_4_1_MINI = "gpt-4.1-mini"

    GPT_4O = "gpt-4o"

    GPT_4O_MINI = "gpt-4o-mini"


=====================================================
# EXCEPTIONS
=====================================================


class OpenAIProviderError(Exception):
    pass


class OpenAIAuthenticationError(OpenAIProviderError):
    pass


class OpenAIRateLimitError(OpenAIProviderError):
    pass


class OpenAIRequestError(OpenAIProviderError):
    pass


=====================================================
# REQUEST MODELS
=====================================================


@dataclass(slots=True)
class OpenAIMessage:
    role: str
    content: str

    def serialize_message(
        self,
    ) -> dict[str, str]:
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
class OpenAIRequest:
    model: OpenAIModel
    messages: list[OpenAIMessage]
    temperature: float = 0.2
    top_p: float = 1.0
    max_tokens: int = DEFAULT_MAX_TOKENS
    stream: bool = False

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "model": self.model.value,
            "messages": [
                message.serialize_message()
                for message in self.messages
            ],
            "temperature": self.temperature,
            "top_p": self.top_p,
            "max_tokens": self.max_tokens,
            "stream": self.stream,
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "model": self.model.value,
            "message_count": len(self.messages),
            "temperature": self.temperature,
            "top_p": self.top_p,
            "max_tokens": self.max_tokens,
            "stream": self.stream,
        }


=====================================================
# RESPONSE MODELS
=====================================================


@dataclass(slots=True)
class OpenAIUsage:
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int

    def serialize_usage(
        self,
    ) -> dict[str, int]:
        return {
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "total_tokens": self.total_tokens,
        }

    def snapshot(
        self,
    ) -> dict[str, int]:
        return self.serialize_usage()


@dataclass(slots=True)
class OpenAIResponse:
    model: str
    content: str
    finish_reason: str | None
    usage: OpenAIUsage
    created_at: datetime

    def serialize_response(
        self,
    ) -> dict[str, Any]:
        return {
            "model": self.model,
            "content": self.content,
            "finish_reason": self.finish_reason,
            "usage": self.usage.serialize_usage(),
            "created_at": self.created_at.isoformat(),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "model": self.model,
            "content_length": len(self.content),
            "finish_reason": self.finish_reason,
            "usage": self.usage.snapshot(),
            "created_at": self.created_at.isoformat(),
        }


=====================================================
# PROVIDER
=====================================================


@dataclass(slots=True)
class OpenAIProvider:
    api_key: str
    timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS

    _client: httpx.AsyncClient | None = None

    async def startup(
        self,
    ) -> None:
        logger.info(
            "starting_openai_provider",
            extra={
                "timeout_seconds": self.timeout_seconds,
            },
        )

        self._client = httpx.AsyncClient(
            timeout=self.timeout_seconds,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
        )

    async def shutdown(
        self,
    ) -> None:
        logger.info(
            "shutting_down_openai_provider",
        )

        if self._client is not None:
            await self._client.aclose()

    async def generate(
        self,
        request: OpenAIRequest,
    ) -> OpenAIResponse:
        logger.info(
            "openai_generation_started",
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
            "openai_generation_completed",
            extra={
                "response": response.snapshot(),
            },
        )

        return response

    async def stream(
        self,
        request: OpenAIRequest,
    ) -> AsyncGenerator[str, None]:
        if self._client is None:
            raise OpenAIProviderError(
                "OpenAI client not initialized",
            )

        payload = request.serialize_request()

        payload["stream"] = True

        logger.info(
            "openai_stream_started",
            extra={
                "request": request.snapshot(),
            },
        )

        async with self._client.stream(
            method="POST",
            url=OPENAI_API_BASE_URL,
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
            request = OpenAIRequest(
                model=OpenAIModel.GPT_4O_MINI,
                messages=[
                    OpenAIMessage(
                        role="user",
                        content="ping",
                    ),
                ],
                max_tokens=8,
            )

            await self.generate(
                request=request,
            )

            return True

        except Exception:
            logger.exception(
                "openai_healthcheck_failed",
            )

            return False

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "provider": "openai",
            "timeout_seconds": self.timeout_seconds,
            "client_initialized": self._client is not None,
            "timestamp_utc": datetime.now(
                UTC,
            ).isoformat(),
        }

    async def _execute_request(
        self,
        request: OpenAIRequest,
    ) -> dict[str, Any]:
        if self._client is None:
            raise OpenAIProviderError(
                "OpenAI client not initialized",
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
                    OpenAIRateLimitError,
                ),
            ),
            reraise=True,
        ):
            with attempt:
                logger.info(
                    "openai_request_attempt",
                    extra={
                        "attempt": attempt.retry_state.attempt_number,
                        "model": request.model.value,
                    },
                )

                response = await self._client.post(
                    url=OPENAI_API_BASE_URL,
                    content=orjson.dumps(payload),
                )

                await self._raise_for_status(
                    response=response,
                )

                return response.json()

        raise OpenAIRequestError(
            "OpenAI request failed after retries",
        )

    async def _raise_for_status(
        self,
        response: httpx.Response,
    ) -> None:
        if response.status_code < 400:
            return

        logger.error(
            "openai_api_error",
            extra={
                "status_code": response.status_code,
                "response_text": response.text,
            },
        )

        if response.status_code == 401:
            raise OpenAIAuthenticationError(
                "Invalid OpenAI API key",
            )

        if response.status_code == 429:
            raise OpenAIRateLimitError(
                "OpenAI rate limit exceeded",
            )

        raise OpenAIRequestError(
            f"OpenAI request failed: {response.status_code}",
        )

    def _build_response(
        self,
        response_payload: dict[str, Any],
    ) -> OpenAIResponse:
        choices = response_payload.get(
            "choices",
            [],
        )

        first_choice = (
            choices[0]
            if choices
            else {}
        )

        message_payload = first_choice.get(
            "message",
            {},
        )

        usage_payload = response_payload.get(
            "usage",
            {},
        )

        usage = OpenAIUsage(
            prompt_tokens=usage_payload.get(
                "prompt_tokens",
                0,
            ),
            completion_tokens=usage_payload.get(
                "completion_tokens",
                0,
            ),
            total_tokens=usage_payload.get(
                "total_tokens",
                0,
            ),
        )

        return OpenAIResponse(
            model=response_payload.get(
                "model",
                "unknown",
            ),
            content=message_payload.get(
                "content",
                "",
            ),
            finish_reason=first_choice.get(
                "finish_reason",
            ),
            usage=usage,
            created_at=datetime.now(
                UTC,
            ),
        )


=====================================================
# FACTORY
=====================================================


def create_openai_provider(
    api_key: str,
    timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS,
) -> OpenAIProvider:
    return OpenAIProvider(
        api_key=api_key,
        timeout_seconds=timeout_seconds,
    )


=====================================================
# DEVELOPMENT ENTRYPOINT
=====================================================


async def _example() -> None:
    provider = create_openai_provider(
        api_key="demo-key",
    )

    await provider.startup()

    request = OpenAIRequest(
        model=OpenAIModel.GPT_4O_MINI,
        messages=[
            OpenAIMessage(
                role="system",
                content=(
                    "You are the AutoCTO AI router."
                ),
            ),
            OpenAIMessage(
                role="user",
                content=(
                    "Explain distributed orchestration."
                ),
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