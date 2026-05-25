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

GOOGLE_API_BASE_URL = (
    "https://generativelanguage.googleapis.com"
)

GOOGLE_API_VERSION = "v1beta"

DEFAULT_TIMEOUT_SECONDS = 120

DEFAULT_MAX_OUTPUT_TOKENS = 4096

=====================================================
# MODEL ENUM
=====================================================


class GoogleModel(StrEnum):
    GEMINI_1_5_PRO = "gemini-1.5-pro"

    GEMINI_1_5_FLASH = "gemini-1.5-flash"

    GEMINI_2_0_FLASH = "gemini-2.0-flash"

    GEMINI_2_5_PRO = "gemini-2.5-pro"


=====================================================
# EXCEPTIONS
=====================================================


class GoogleProviderError(Exception):
    pass


class GoogleAuthenticationError(
    GoogleProviderError,
):
    pass


class GoogleRateLimitError(
    GoogleProviderError,
):
    pass


class GoogleRequestError(
    GoogleProviderError,
):
    pass


=====================================================
# REQUEST MODELS
=====================================================


@dataclass(slots=True)
class GoogleMessage:
    role: str
    content: str

    def serialize_message(
        self,
    ) -> dict[str, Any]:
        return {
            "role": self.role,
            "parts": [
                {
                    "text": self.content,
                },
            ],
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "role": self.role,
            "content_length": len(
                self.content,
            ),
        }


@dataclass(slots=True)
class GoogleRequest:
    model: GoogleModel
    messages: list[GoogleMessage]
    temperature: float = 0.2
    top_p: float = 1.0
    max_output_tokens: int = (
        DEFAULT_MAX_OUTPUT_TOKENS
    )
    stream: bool = False

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "contents": [
                message.serialize_message()
                for message in self.messages
            ],
            "generationConfig": {
                "temperature": self.temperature,
                "topP": self.top_p,
                "maxOutputTokens": (
                    self.max_output_tokens
                ),
            },
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "model": self.model.value,
            "message_count": len(
                self.messages,
            ),
            "temperature": self.temperature,
            "top_p": self.top_p,
            "max_output_tokens": (
                self.max_output_tokens
            ),
            "stream": self.stream,
        }


=====================================================
# RESPONSE MODELS
=====================================================


@dataclass(slots=True)
class GoogleUsage:
    prompt_token_count: int
    candidates_token_count: int
    total_token_count: int

    def serialize_usage(
        self,
    ) -> dict[str, int]:
        return {
            "prompt_token_count": (
                self.prompt_token_count
            ),
            "candidates_token_count": (
                self.candidates_token_count
            ),
            "total_token_count": (
                self.total_token_count
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, int]:
        return self.serialize_usage()


@dataclass(slots=True)
class GoogleResponse:
    model: str
    content: str
    finish_reason: str | None
    usage: GoogleUsage
    created_at: datetime

    def serialize_response(
        self,
    ) -> dict[str, Any]:
        return {
            "model": self.model,
            "content": self.content,
            "finish_reason": self.finish_reason,
            "usage": self.usage.serialize_usage(),
            "created_at": (
                self.created_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "model": self.model,
            "content_length": len(
                self.content,
            ),
            "finish_reason": (
                self.finish_reason
            ),
            "usage": self.usage.snapshot(),
            "created_at": (
                self.created_at.isoformat()
            ),
        }


=====================================================
# PROVIDER
=====================================================


@dataclass(slots=True)
class GoogleProvider:
    api_key: str
    timeout_seconds: int = (
        DEFAULT_TIMEOUT_SECONDS
    )

    _client: httpx.AsyncClient | None = None

    async def startup(
        self,
    ) -> None:
        logger.info(
            "starting_google_provider",
            extra={
                "timeout_seconds": (
                    self.timeout_seconds
                ),
            },
        )

        self._client = httpx.AsyncClient(
            timeout=self.timeout_seconds,
            headers={
                "Content-Type": (
                    "application/json"
                ),
            },
        )

    async def shutdown(
        self,
    ) -> None:
        logger.info(
            "shutting_down_google_provider",
        )

        if self._client is not None:
            await self._client.aclose()

    async def generate(
        self,
        request: GoogleRequest,
    ) -> GoogleResponse:
        logger.info(
            "google_generation_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        response_payload = (
            await self._execute_request(
                request=request,
            )
        )

        response = self._build_response(
            response_payload=response_payload,
            model=request.model.value,
        )

        logger.info(
            "google_generation_completed",
            extra={
                "response": (
                    response.snapshot()
                ),
            },
        )

        return response

    async def stream(
        self,
        request: GoogleRequest,
    ) -> AsyncGenerator[str, None]:
        if self._client is None:
            raise GoogleProviderError(
                "Google client not initialized",
            )

        payload = (
            request.serialize_request()
        )

        url = self._build_stream_url(
            model=request.model.value,
        )

        logger.info(
            "google_stream_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        async with self._client.stream(
            method="POST",
            url=url,
            content=orjson.dumps(payload),
        ) as response:
            await self._raise_for_status(
                response=response,
            )

            async for line in (
                response.aiter_lines()
            ):
                if not line:
                    continue

                yield line

    async def healthcheck(
        self,
    ) -> bool:
        try:
            request = GoogleRequest(
                model=(
                    GoogleModel.GEMINI_1_5_FLASH
                ),
                messages=[
                    GoogleMessage(
                        role="user",
                        content="ping",
                    ),
                ],
                max_output_tokens=8,
            )

            await self.generate(
                request=request,
            )

            return True

        except Exception:
            logger.exception(
                "google_healthcheck_failed",
            )

            return False

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "provider": "google",
            "timeout_seconds": (
                self.timeout_seconds
            ),
            "client_initialized": (
                self._client is not None
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    async def _execute_request(
        self,
        request: GoogleRequest,
    ) -> dict[str, Any]:
        if self._client is None:
            raise GoogleProviderError(
                "Google client not initialized",
            )

        payload = (
            request.serialize_request()
        )

        url = self._build_generate_url(
            model=request.model.value,
        )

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
                    GoogleRateLimitError,
                ),
            ),
            reraise=True,
        ):
            with attempt:
                logger.info(
                    "google_request_attempt",
                    extra={
                        "attempt": (
                            attempt.retry_state.attempt_number
                        ),
                        "model": (
                            request.model.value
                        ),
                    },
                )

                response = (
                    await self._client.post(
                        url=url,
                        content=orjson.dumps(
                            payload,
                        ),
                    )
                )

                await self._raise_for_status(
                    response=response,
                )

                return response.json()

        raise GoogleRequestError(
            "Google request failed after retries",
        )

    async def _raise_for_status(
        self,
        response: httpx.Response,
    ) -> None:
        if response.status_code < 400:
            return

        logger.error(
            "google_api_error",
            extra={
                "status_code": (
                    response.status_code
                ),
                "response_text": (
                    response.text
                ),
            },
        )

        if response.status_code == 401:
            raise GoogleAuthenticationError(
                "Invalid Google API key",
            )

        if response.status_code == 429:
            raise GoogleRateLimitError(
                "Google rate limit exceeded",
            )

        raise GoogleRequestError(
            (
                "Google request failed: "
                f"{response.status_code}"
            ),
        )

    def _build_generate_url(
        self,
        model: str,
    ) -> str:
        return (
            f"{GOOGLE_API_BASE_URL}/"
            f"{GOOGLE_API_VERSION}/models/"
            f"{model}:generateContent"
            f"?key={self.api_key}"
        )

    def _build_stream_url(
        self,
        model: str,
    ) -> str:
        return (
            f"{GOOGLE_API_BASE_URL}/"
            f"{GOOGLE_API_VERSION}/models/"
            f"{model}:streamGenerateContent"
            f"?alt=sse"
            f"&key={self.api_key}"
        )

    def _build_response(
        self,
        response_payload: dict[str, Any],
        model: str,
    ) -> GoogleResponse:
        candidates = response_payload.get(
            "candidates",
            [],
        )

        first_candidate = (
            candidates[0]
            if candidates
            else {}
        )

        content_payload = (
            first_candidate.get(
                "content",
                {},
            )
        )

        parts = content_payload.get(
            "parts",
            [],
        )

        generated_content = "\n".join(
            part.get("text", "")
            for part in parts
        )

        usage_payload = response_payload.get(
            "usageMetadata",
            {},
        )

        usage = GoogleUsage(
            prompt_token_count=(
                usage_payload.get(
                    "promptTokenCount",
                    0,
                )
            ),
            candidates_token_count=(
                usage_payload.get(
                    "candidatesTokenCount",
                    0,
                )
            ),
            total_token_count=(
                usage_payload.get(
                    "totalTokenCount",
                    0,
                )
            ),
        )

        return GoogleResponse(
            model=model,
            content=generated_content,
            finish_reason=(
                first_candidate.get(
                    "finishReason",
                )
            ),
            usage=usage,
            created_at=datetime.now(
                UTC,
            ),
        )


=====================================================
# FACTORY
=====================================================


def create_google_provider(
    api_key: str,
    timeout_seconds: int = (
        DEFAULT_TIMEOUT_SECONDS
    ),
) -> GoogleProvider:
    return GoogleProvider(
        api_key=api_key,
        timeout_seconds=timeout_seconds,
    )


=====================================================
# DEVELOPMENT ENTRYPOINT
=====================================================


async def _example() -> None:
    provider = create_google_provider(
        api_key="demo-key",
    )

    await provider.startup()

    request = GoogleRequest(
        model=GoogleModel.GEMINI_1_5_FLASH,
        messages=[
            GoogleMessage(
                role="user",
                content=(
                    "Explain autonomous "
                    "workflow orchestration."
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