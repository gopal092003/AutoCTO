import axios, {
    AxiosError,
    AxiosInstance,
    AxiosRequestConfig,
    AxiosResponse,
} from "axios"

import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"


export enum HttpClientStatus {

    PENDING = "pending",

    ACTIVE = "active",

    DEGRADED = "degraded",

    FAILED = "failed",

    DISABLED = "disabled",
}


export enum HttpRequestMethod {

    GET = "GET",

    POST = "POST",

    PUT = "PUT",

    PATCH = "PATCH",

    DELETE = "DELETE",
}


export enum HttpAuthenticationStrategy {

    NONE = "none",

    BEARER = "bearer",

    API_KEY = "api_key",

    BASIC = "basic",
}


export interface HttpRequest {

    requestId: string

    method: HttpRequestMethod

    url: string

    headers: Record<
        string,
        string
    >

    query?: Record<
        string,
        string
    >

    body?: unknown

    timeoutMs?: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface HttpResponse
    extends SnapshotSerializable {

    successful: boolean

    statusCode: number

    headers: Record<
        string,
        string
    >

    body: unknown

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface HttpClientMetrics
    extends SnapshotSerializable {

    totalRequests: number

    successfulRequests: number

    failedRequests: number

    totalRetries: number

    averageLatencyMs: number
}


export interface HttpClientConfiguration {

    baseUrl?: string

    timeoutMs: number

    retryLimit: number

    authenticationStrategy: (
        HttpAuthenticationStrategy
    )

    bearerToken?: string

    apiKey?: string

    apiKeyHeader?: string

    defaultHeaders: Record<
        string,
        string
    >
}


export class HttpClient
    implements SnapshotSerializable {

    public readonly clientId: string

    public readonly configuration: (
        HttpClientConfiguration
    )

    public readonly axiosClient: (
        AxiosInstance
    )

    public readonly createdAt: string

    public status: (
        HttpClientStatus
    )

    public totalRequests: number

    public successfulRequests: number

    public failedRequests: number

    public totalRetries: number

    public averageLatencyMs: number

    public constructor(
        configuration: (
            HttpClientConfiguration
        ),
    ) {

        this.clientId = (
            crypto.randomUUID()
        )

        this.configuration = (
            configuration
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            HttpClientStatus
            .PENDING
        )

        this.totalRequests = 0

        this.successfulRequests = 0

        this.failedRequests = 0

        this.totalRetries = 0

        this.averageLatencyMs = 0

        this.axiosClient = (
            axios.create(
                {
                    baseURL: (
                        configuration
                        .baseUrl
                    ),

                    timeout: (
                        configuration
                        .timeoutMs
                    ),

                    headers: (
                        configuration
                        .defaultHeaders
                    ),
                },
            )
        )
    }

    public activate(): void {

        this.status = (
            HttpClientStatus
            .ACTIVE
        )
    }

    public degrade(): void {

        this.status = (
            HttpClientStatus
            .DEGRADED
        )
    }

    public fail(): void {

        this.status = (
            HttpClientStatus
            .FAILED
        )
    }

    public disable(): void {

        this.status = (
            HttpClientStatus
            .DISABLED
        )
    }

    public async get(
        request: HttpRequest,
    ): Promise<
        HttpResponse
    > {

        return (
            await this.execute(
                {
                    ...request,

                    method: (
                        HttpRequestMethod
                        .GET
                    ),
                },
            )
        )
    }

    public async post(
        request: HttpRequest,
    ): Promise<
        HttpResponse
    > {

        return (
            await this.execute(
                {
                    ...request,

                    method: (
                        HttpRequestMethod
                        .POST
                    ),
                },
            )
        )
    }

    public async put(
        request: HttpRequest,
    ): Promise<
        HttpResponse
    > {

        return (
            await this.execute(
                {
                    ...request,

                    method: (
                        HttpRequestMethod
                        .PUT
                    ),
                },
            )
        )
    }

    public async patch(
        request: HttpRequest,
    ): Promise<
        HttpResponse
    > {

        return (
            await this.execute(
                {
                    ...request,

                    method: (
                        HttpRequestMethod
                        .PATCH
                    ),
                },
            )
        )
    }

    public async delete(
        request: HttpRequest,
    ): Promise<
        HttpResponse
    > {

        return (
            await this.execute(
                {
                    ...request,

                    method: (
                        HttpRequestMethod
                        .DELETE
                    ),
                },
            )
        )
    }

    public async execute(
        request: HttpRequest,
    ): Promise<
        HttpResponse
    > {

        const startedAt = (
            performance.now()
        )

        this.totalRequests += 1

        let currentAttempt = 0

        while (
            currentAttempt
            <= this.configuration
            .retryLimit
        ) {

            try {

                const axiosRequest: (
                    AxiosRequestConfig
                ) = {

                    method: (
                        request.method
                    ),

                    url: request.url,

                    headers: (
                        this
                        .buildHeaders(
                            request
                            .headers,
                        )
                    ),

                    params: (
                        request.query
                    ),

                    data: (
                        request.body
                    ),

                    timeout: (
                        request.timeoutMs
                        ?? this
                        .configuration
                        .timeoutMs
                    ),
                }

                const response = (
                    await this
                    .axiosClient
                    .request(
                        axiosRequest,
                    )
                )

                const latencyMs = (
                    performance.now()
                    - startedAt
                )

                this.successfulRequests += 1

                this.averageLatencyMs = (
                    (
                        this
                        .averageLatencyMs
                        + latencyMs
                    )
                    / 2
                )

                return (
                    this
                    .buildResponse(
                        true,
                        response,
                        latencyMs,
                    )
                )

            } catch (error) {

                currentAttempt += 1

                this.totalRetries += 1

                if (
                    currentAttempt
                    > this
                    .configuration
                    .retryLimit
                ) {

                    this.failedRequests += 1

                    this.fail()

                    return (
                        this
                        .buildFailureResponse(
                            error,
                            performance.now()
                            - startedAt,
                        )
                    )
                }
            }
        }

        this.failedRequests += 1

        return (
            this
            .buildFailureResponse(
                new Error(
                    "HTTP request failed",
                ),
                performance.now()
                - startedAt,
            )
        )
    }

    public metrics(
    ): HttpClientMetrics {

        return {
            totalRequests: (
                this.totalRequests
            ),

            successfulRequests: (
                this
                .successfulRequests
            ),

            failedRequests: (
                this
                .failedRequests
            ),

            totalRetries: (
                this.totalRetries
            ),

            averageLatencyMs: (
                this
                .averageLatencyMs
            ),

            snapshot: () => {

                return {
                    totalRequests: (
                        this
                        .totalRequests
                    ),

                    successfulRequests: (
                        this
                        .successfulRequests
                    ),

                    failedRequests: (
                        this
                        .failedRequests
                    ),

                    totalRetries: (
                        this
                        .totalRetries
                    ),

                    averageLatencyMs: (
                        this
                        .averageLatencyMs
                    ),
                }
            },

            serialize: () => {

                return {
                    totalRequests: (
                        this
                        .totalRequests
                    ),

                    successfulRequests: (
                        this
                        .successfulRequests
                    ),

                    failedRequests: (
                        this
                        .failedRequests
                    ),

                    totalRetries: (
                        this
                        .totalRetries
                    ),

                    averageLatencyMs: (
                        this
                        .averageLatencyMs
                    ),
                }
            },
        }
    }

    public snapshot(): JsonObject {

        return {
            clientId: (
                this.clientId
            ),

            status: this.status,

            configuration: {
                baseUrl: (
                    this
                    .configuration
                    .baseUrl
                ),

                timeoutMs: (
                    this
                    .configuration
                    .timeoutMs
                ),

                retryLimit: (
                    this
                    .configuration
                    .retryLimit
                ),

                authenticationStrategy: (
                    this
                    .configuration
                    .authenticationStrategy
                ),
            },

            totalRequests: (
                this.totalRequests
            ),

            successfulRequests: (
                this
                .successfulRequests
            ),

            failedRequests: (
                this
                .failedRequests
            ),

            totalRetries: (
                this.totalRetries
            ),

            averageLatencyMs: (
                this
                .averageLatencyMs
            ),

            metrics: (
                this.metrics()
                .snapshot()
            ),

            createdAt: (
                this.createdAt
            ),
        }
    }

    public serialize(): JsonObject {

        return this.snapshot()
    }

    private buildHeaders(
        requestHeaders: Record<
            string,
            string
        >,
    ): Record<
        string,
        string
    > {

        const headers = {
            ...this
            .configuration
            .defaultHeaders,

            ...requestHeaders,
        }

        if (
            this.configuration
            .authenticationStrategy
            === HttpAuthenticationStrategy
            .BEARER
            && this
            .configuration
            .bearerToken
        ) {

            headers.Authorization = (
                `Bearer ${this.configuration.bearerToken}`
            )
        }

        if (
            this.configuration
            .authenticationStrategy
            === HttpAuthenticationStrategy
            .API_KEY
            && this
            .configuration
            .apiKey
            && this
            .configuration
            .apiKeyHeader
        ) {

            headers[
                this.configuration
                .apiKeyHeader
            ] = (
                this
                .configuration
                .apiKey
            )
        }

        return headers
    }

    private buildResponse(
        successful: boolean,
        response: AxiosResponse,
        latencyMs: number,
    ): HttpResponse {

        return {
            successful,

            statusCode: (
                response.status
            ),

            headers: (
                response.headers
                as Record<
                    string,
                    string
                >
            ),

            body: response.data,

            latencyMs,

            metadata: {
                clientId: (
                    this.clientId
                ),
            },

            createdAt: (
                new Date()
                .toISOString()
            ),

            snapshot: () => {

                return {
                    successful,

                    statusCode: (
                        response.status
                    ),

                    latencyMs,

                    metadata: {
                        clientId: (
                            this
                            .clientId
                        ),
                    },

                    createdAt: (
                        new Date()
                        .toISOString()
                    ),
                }
            },

            serialize: () => {

                return {
                    successful,

                    statusCode: (
                        response.status
                    ),

                    headers: (
                        response
                        .headers
                    ),

                    body: (
                        response
                        .data
                    ),

                    latencyMs,

                    metadata: {
                        clientId: (
                            this
                            .clientId
                        ),
                    },

                    createdAt: (
                        new Date()
                        .toISOString()
                    ),
                }
            },
        }
    }

    private buildFailureResponse(
        error: unknown,
        latencyMs: number,
    ): HttpResponse {

        const axiosError = (
            error as AxiosError
        )

        return {
            successful: false,

            statusCode: (
                axiosError
                .response?.status
                ?? 500
            ),

            headers: {},

            body: {
                error:
                    axiosError.message,
            },

            latencyMs,

            metadata: {
                clientId: (
                    this.clientId
                ),
            },

            createdAt: (
                new Date()
                .toISOString()
            ),

            snapshot: () => {

                return {
                    successful: false,

                    statusCode: (
                        axiosError
                        .response
                        ?.status
                        ?? 500
                    ),

                    latencyMs,

                    metadata: {
                        clientId: (
                            this
                            .clientId
                        ),
                    },

                    createdAt: (
                        new Date()
                        .toISOString()
                    ),
                }
            },

            serialize: () => {

                return {
                    successful: false,

                    statusCode: (
                        axiosError
                        .response
                        ?.status
                        ?? 500
                    ),

                    headers: {},

                    body: {
                        error:
                            axiosError
                            .message,
                    },

                    latencyMs,

                    metadata: {
                        clientId: (
                            this
                            .clientId
                        ),
                    },

                    createdAt: (
                        new Date()
                        .toISOString()
                    ),
                }
            },
        }
    }
}


export function createHttpRequest(
    method: HttpRequestMethod,
    url: string,
    headers?: Record<
        string,
        string
    >,
    body?: unknown,
    query?: Record<
        string,
        string
    >,
    metadata?: Record<
        string,
        string
    >,
): HttpRequest {

    return {
        requestId: (
            crypto.randomUUID()
        ),

        method,

        url,

        headers: (
            headers ?? {}
        ),

        query,

        body,

        metadata: (
            metadata ?? {}
        ),

        createdAt: (
            new Date()
            .toISOString()
        ),
    }
}


export function createHttpClient(
    configuration?: Partial<
        HttpClientConfiguration
    >,
): HttpClient {

    const client = (
        new HttpClient(
            {
                baseUrl: (
                    configuration
                    ?.baseUrl
                ),

                timeoutMs: (
                    configuration
                    ?.timeoutMs
                    ?? 30000
                ),

                retryLimit: (
                    configuration
                    ?.retryLimit
                    ?? 3
                ),

                authenticationStrategy: (
                    configuration
                    ?.authenticationStrategy
                    ?? HttpAuthenticationStrategy
                    .NONE
                ),

                bearerToken: (
                    configuration
                    ?.bearerToken
                ),

                apiKey: (
                    configuration
                    ?.apiKey
                ),

                apiKeyHeader: (
                    configuration
                    ?.apiKeyHeader
                ),

                defaultHeaders: (
                    configuration
                    ?.defaultHeaders
                    ?? {
                        "Content-Type": (
                            "application/json"
                        ),
                    }
                ),
            },
        )
    )

    client.activate()

    return client
}