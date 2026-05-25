import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"

import {
    CommunicationChannel,
    CommunicationEnvelope,
    CommunicationMessage,
    CommunicationMetrics,
    CommunicationParticipant,
    CommunicationStatus,
    createCommunicationAcknowledgement,
    createCommunicationEnvelope,
} from "./types.js"


export enum ProtocolStatus {

    PENDING = "pending",

    ACTIVE = "active",

    DEGRADED = "degraded",

    FAILED = "failed",

    DISABLED = "disabled",
}


export enum DeliveryGuarantee {

    AT_MOST_ONCE = (
        "at_most_once"
    ),

    AT_LEAST_ONCE = (
        "at_least_once"
    ),

    EXACTLY_ONCE = (
        "exactly_once"
    ),
}


export enum ProtocolTransport {

    MEMORY = "memory",

    HTTP = "http",

    WEBSOCKET = "websocket",

    MESSAGE_QUEUE = (
        "message_queue"
    ),
}


export interface ProtocolConfiguration {

    protocolName: string

    transport: (
        ProtocolTransport
    )

    deliveryGuarantee: (
        DeliveryGuarantee
    )

    acknowledgementTimeoutMs: number

    messageRetentionMs: number

    maxRetries: number
}


export interface MessageHandler {

    handlerId: string

    subjectPattern: string

    handle(
        message: (
            CommunicationMessage
        ),
    ): Promise<void>
}


export interface ProtocolDispatchResult
    extends SnapshotSerializable {

    successful: boolean

    envelopeId: string

    messageId: string

    latencyMs: number

    retries: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export class CommunicationProtocol
    implements SnapshotSerializable {

    public readonly protocolId: string

    public readonly configuration: (
        ProtocolConfiguration
    )

    public readonly channels: Map<
        string,
        CommunicationChannel
    >

    public readonly handlers: Map<
        string,
        MessageHandler
    >

    public readonly envelopes: Map<
        string,
        CommunicationEnvelope
    >

    public readonly createdAt: string

    public status: (
        ProtocolStatus
    )

    public totalMessages: number

    public sentMessages: number

    public receivedMessages: number

    public failedMessages: number

    public acknowledgedMessages: number

    public constructor(
        configuration: (
            ProtocolConfiguration
        ),
    ) {

        this.protocolId = (
            crypto.randomUUID()
        )

        this.configuration = (
            configuration
        )

        this.channels = new Map()

        this.handlers = new Map()

        this.envelopes = new Map()

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            ProtocolStatus
            .PENDING
        )

        this.totalMessages = 0

        this.sentMessages = 0

        this.receivedMessages = 0

        this.failedMessages = 0

        this.acknowledgedMessages = 0
    }

    public activate(): void {

        this.status = (
            ProtocolStatus
            .ACTIVE
        )
    }

    public degrade(): void {

        this.status = (
            ProtocolStatus
            .DEGRADED
        )
    }

    public fail(): void {

        this.status = (
            ProtocolStatus
            .FAILED
        )
    }

    public disable(): void {

        this.status = (
            ProtocolStatus
            .DISABLED
        )
    }

    public registerChannel(
        channel: (
            CommunicationChannel
        ),
    ): void {

        this.channels.set(
            channel.channelId,
            channel,
        )
    }

    public registerHandler(
        handler: (
            MessageHandler
        ),
    ): void {

        this.handlers.set(
            handler.handlerId,
            handler,
        )
    }

    public async dispatch(
        message: (
            CommunicationMessage
        ),
    ): Promise<
        ProtocolDispatchResult
    > {

        const startedAt = (
            performance.now()
        )

        this.totalMessages += 1

        message.status = (
            CommunicationStatus
            .QUEUED
        )

        const envelope = (
            createCommunicationEnvelope(
                message,
            )
        )

        this.envelopes.set(
            envelope.envelopeId,
            envelope,
        )

        let retries = 0

        try {

            while (
                retries
                <= this.configuration
                .maxRetries
            ) {

                try {

                    message.status = (
                        CommunicationStatus
                        .SENT
                    )

                    message.updatedAt = (
                        new Date()
                        .toISOString()
                    )

                    this.sentMessages += 1

                    await this.routeMessage(
                        message,
                    )

                    message.status = (
                        CommunicationStatus
                        .RECEIVED
                    )

                    message.updatedAt = (
                        new Date()
                        .toISOString()
                    )

                    this.receivedMessages += 1

                    for (
                        const recipient
                        of message
                        .recipients
                    ) {

                        const acknowledgement = (
                            createCommunicationAcknowledgement(
                                message
                                .messageId,
                                recipient
                                .participantId,
                                true,
                            )
                        )

                        envelope
                            .acknowledge(
                                acknowledgement,
                            )

                        this
                            .acknowledgedMessages += 1
                    }

                    return (
                        this
                        .buildDispatchResult(
                            true,
                            envelope
                            .envelopeId,
                            message
                            .messageId,
                            performance.now()
                            - startedAt,
                            retries,
                        )
                    )

                } catch (error) {

                    retries += 1

                    if (
                        retries
                        > this
                        .configuration
                        .maxRetries
                    ) {

                        this
                            .failedMessages += 1

                        message.status = (
                            CommunicationStatus
                            .FAILED
                        )

                        message.updatedAt = (
                            new Date()
                            .toISOString()
                        )

                        this.fail()

                        return (
                            this
                            .buildDispatchResult(
                                false,
                                envelope
                                .envelopeId,
                                message
                                .messageId,
                                performance.now()
                                - startedAt,
                                retries,
                                {
                                    error:
                                        error instanceof Error
                                            ? error.message
                                            : "Unknown dispatch failure",
                                },
                            )
                        )
                    }
                }
            }

            return (
                this
                .buildDispatchResult(
                    false,
                    envelope
                    .envelopeId,
                    message
                    .messageId,
                    performance.now()
                    - startedAt,
                    retries,
                )
            )

        } catch (error) {

            this.failedMessages += 1

            this.fail()

            return (
                this
                .buildDispatchResult(
                    false,
                    envelope
                    .envelopeId,
                    message
                    .messageId,
                    performance.now()
                    - startedAt,
                    retries,
                    {
                        error:
                            error instanceof Error
                                ? error.message
                                : "Unknown protocol failure",
                    },
                )
            )
        }
    }

    public async broadcast(
        channelId: string,
        message: (
            CommunicationMessage
        ),
    ): Promise<
        ProtocolDispatchResult[]
    > {

        const channel = (
            this.channels.get(
                channelId,
            )
        )

        if (
            channel === undefined
        ) {

            throw new Error(
                "Communication channel not found",
            )
        }

        const dispatchResults: (
            ProtocolDispatchResult[]
        ) = []

        for (
            const participant
            of channel
            .participants
        ) {

            const participantMessage = {
                ...message,

                recipients: [
                    participant,
                ],
            }

            const result = (
                await this.dispatch(
                    participantMessage,
                )
            )

            dispatchResults.push(
                result,
            )
        }

        return dispatchResults
    }

    public metrics(
    ): CommunicationMetrics {

        return {
            totalMessages: (
                this.totalMessages
            ),

            sentMessages: (
                this.sentMessages
            ),

            receivedMessages: (
                this
                .receivedMessages
            ),

            failedMessages: (
                this.failedMessages
            ),

            acknowledgedMessages: (
                this
                .acknowledgedMessages
            ),

            activeChannels: (
                this.channels
                .size
            ),

            snapshot: () => {

                return {
                    totalMessages: (
                        this
                        .totalMessages
                    ),

                    sentMessages: (
                        this
                        .sentMessages
                    ),

                    receivedMessages: (
                        this
                        .receivedMessages
                    ),

                    failedMessages: (
                        this
                        .failedMessages
                    ),

                    acknowledgedMessages: (
                        this
                        .acknowledgedMessages
                    ),

                    activeChannels: (
                        this
                        .channels
                        .size
                    ),
                }
            },

            serialize: () => {

                return {
                    totalMessages: (
                        this
                        .totalMessages
                    ),

                    sentMessages: (
                        this
                        .sentMessages
                    ),

                    receivedMessages: (
                        this
                        .receivedMessages
                    ),

                    failedMessages: (
                        this
                        .failedMessages
                    ),

                    acknowledgedMessages: (
                        this
                        .acknowledgedMessages
                    ),

                    activeChannels: (
                        this
                        .channels
                        .size
                    ),
                }
            },
        }
    }

    public snapshot(): JsonObject {

        return {
            protocolId: (
                this.protocolId
            ),

            protocolName: (
                this
                .configuration
                .protocolName
            ),

            transport: (
                this
                .configuration
                .transport
            ),

            deliveryGuarantee: (
                this
                .configuration
                .deliveryGuarantee
            ),

            status: this.status,

            totalMessages: (
                this.totalMessages
            ),

            sentMessages: (
                this.sentMessages
            ),

            receivedMessages: (
                this
                .receivedMessages
            ),

            failedMessages: (
                this.failedMessages
            ),

            acknowledgedMessages: (
                this
                .acknowledgedMessages
            ),

            activeChannels: (
                this.channels
                .size
            ),

            registeredHandlers: (
                this.handlers
                .size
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

    private async routeMessage(
        message: (
            CommunicationMessage
        ),
    ): Promise<void> {

        const matchingHandlers = (
            Array.from(
                this.handlers
                .values(),
            )
            .filter(
                (
                    handler,
                ) => {

                    return (
                        this
                        .matchesSubjectPattern(
                            handler
                            .subjectPattern,
                            message
                            .subject,
                        )
                    )
                },
            )
        )

        if (
            matchingHandlers.length
            === 0
        ) {

            return
        }

        for (
            const handler
            of matchingHandlers
        ) {

            await handler.handle(
                message,
            )
        }
    }

    private matchesSubjectPattern(
        pattern: string,
        subject: string,
    ): boolean {

        if (
            pattern === "*"
        ) {

            return true
        }

        if (
            pattern === subject
        ) {

            return true
        }

        if (
            pattern.endsWith(
                "*",
            )
        ) {

            const prefix = (
                pattern.slice(
                    0,
                    -1,
                )
            )

            return subject
                .startsWith(
                    prefix,
                )
        }

        return false
    }

    private buildDispatchResult(
        successful: boolean,
        envelopeId: string,
        messageId: string,
        latencyMs: number,
        retries: number,
        metadata?: Record<
            string,
            string
        >,
    ): ProtocolDispatchResult {

        return {
            successful,

            envelopeId,

            messageId,

            latencyMs,

            retries,

            metadata: (
                metadata ?? {}
            ),

            createdAt: (
                new Date()
                .toISOString()
            ),

            snapshot: () => {

                return {
                    successful,

                    envelopeId,

                    messageId,

                    latencyMs,

                    retries,

                    metadata: (
                        metadata
                        ?? {}
                    ),

                    createdAt: (
                        new Date()
                        .toISOString()
                    ),
                }
            },

            serialize: () => {

                return {
                    successful,

                    envelopeId,

                    messageId,

                    latencyMs,

                    retries,

                    metadata: (
                        metadata
                        ?? {}
                    ),

                    createdAt: (
                        new Date()
                        .toISOString()
                    ),
                }
            },
        }
    }
}


export function createMessageHandler(
    subjectPattern: string,
    handle: (
        message: (
            CommunicationMessage
        ),
    ) => Promise<void>,
): MessageHandler {

    return {
        handlerId: (
            crypto.randomUUID()
        ),

        subjectPattern,

        handle,
    }
}


export function createCommunicationProtocol(
    configuration?: Partial<
        ProtocolConfiguration
    >,
): CommunicationProtocol {

    const protocol = (
        new CommunicationProtocol(
            {
                protocolName: (
                    configuration
                    ?.protocolName
                    ?? "autocto-protocol"
                ),

                transport: (
                    configuration
                    ?.transport
                    ?? ProtocolTransport
                    .MEMORY
                ),

                deliveryGuarantee: (
                    configuration
                    ?.deliveryGuarantee
                    ?? DeliveryGuarantee
                    .AT_LEAST_ONCE
                ),

                acknowledgementTimeoutMs: (
                    configuration
                    ?.acknowledgementTimeoutMs
                    ?? 5000
                ),

                messageRetentionMs: (
                    configuration
                    ?.messageRetentionMs
                    ?? 86400000
                ),

                maxRetries: (
                    configuration
                    ?.maxRetries
                    ?? 3
                ),
            },
        )
    )

    protocol.activate()

    return protocol
}