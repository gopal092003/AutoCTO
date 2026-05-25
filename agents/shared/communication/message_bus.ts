import {
    EventEmitter,
} from "node:events"

import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"

import {
    CommunicationMessage,
    CommunicationMetrics,
    CommunicationParticipant,
    CommunicationStatus,
    createCommunicationAcknowledgement,
    createCommunicationChannel,
    createCommunicationEnvelope,
    createCommunicationMessage,
    CommunicationChannelType,
    CommunicationMessageType,
    CommunicationPriority,
    CommunicationEnvelope,
    CommunicationChannel,
} from "./types.js"

import {
    CommunicationProtocol,
    createCommunicationProtocol,
    DeliveryGuarantee,
    ProtocolTransport,
} from "./protocol.js"


export enum MessageBusStatus {

    PENDING = "pending",

    ACTIVE = "active",

    DEGRADED = "degraded",

    FAILED = "failed",

    DISABLED = "disabled",
}


export enum BusSubscriptionMode {

    FAN_OUT = "fan_out",

    ROUND_ROBIN = (
        "round_robin"
    ),

    PRIORITY = "priority",
}


export interface MessageSubscription {

    subscriptionId: string

    channelId: string

    participant: (
        CommunicationParticipant
    )

    subjectPattern: string

    subscriptionMode: (
        BusSubscriptionMode
    )

    callback(
        message: (
            CommunicationMessage
        ),
    ): Promise<void>

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface MessageBusDispatchResult
    extends SnapshotSerializable {

    successful: boolean

    envelopeId: string

    deliveredRecipients: number

    failedRecipients: number

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface MessageBusMetrics
    extends SnapshotSerializable {

    totalMessages: number

    deliveredMessages: number

    failedMessages: number

    totalSubscriptions: number

    activeChannels: number

    activeParticipants: number
}


export class MessageBus
    extends EventEmitter
    implements SnapshotSerializable {

    public readonly busId: string

    public readonly protocol: (
        CommunicationProtocol
    )

    public readonly subscriptions: Map<
        string,
        MessageSubscription[]
    >

    public readonly envelopes: Map<
        string,
        CommunicationEnvelope
    >

    public readonly channels: Map<
        string,
        CommunicationChannel
    >

    public readonly createdAt: string

    public status: (
        MessageBusStatus
    )

    public totalMessages: number

    public deliveredMessages: number

    public failedMessages: number

    public constructor() {

        super()

        this.busId = (
            crypto.randomUUID()
        )

        this.protocol = (
            createCommunicationProtocol(
                {
                    protocolName: (
                        "autocto-message-bus"
                    ),

                    transport: (
                        ProtocolTransport
                        .MEMORY
                    ),

                    deliveryGuarantee: (
                        DeliveryGuarantee
                        .AT_LEAST_ONCE
                    ),
                },
            )
        )

        this.subscriptions = (
            new Map()
        )

        this.envelopes = (
            new Map()
        )

        this.channels = (
            new Map()
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            MessageBusStatus
            .PENDING
        )

        this.totalMessages = 0

        this.deliveredMessages = 0

        this.failedMessages = 0
    }

    public activate(): void {

        this.status = (
            MessageBusStatus
            .ACTIVE
        )
    }

    public degrade(): void {

        this.status = (
            MessageBusStatus
            .DEGRADED
        )
    }

    public fail(): void {

        this.status = (
            MessageBusStatus
            .FAILED
        )
    }

    public disable(): void {

        this.status = (
            MessageBusStatus
            .DISABLED
        )
    }

    public createChannel(
        channelName: string,
        channelType: (
            CommunicationChannelType
        ),
        participants?: (
            CommunicationParticipant[]
        ),
        metadata?: Record<
            string,
            string
        >,
    ): CommunicationChannel {

        const channel = (
            createCommunicationChannel(
                channelName,
                channelType,
                participants,
                metadata,
            )
        )

        this.channels.set(
            channel.channelId,
            channel,
        )

        this.protocol
            .registerChannel(
                channel,
            )

        return channel
    }

    public subscribe(
        channelId: string,
        participant: (
            CommunicationParticipant
        ),
        subjectPattern: string,
        callback: (
            message: (
                CommunicationMessage
            ),
        ) => Promise<void>,
        subscriptionMode?: (
            BusSubscriptionMode
        ),
        metadata?: Record<
            string,
            string
        >,
    ): MessageSubscription {

        const subscription: (
            MessageSubscription
        ) = {

            subscriptionId: (
                crypto.randomUUID()
            ),

            channelId,

            participant,

            subjectPattern,

            subscriptionMode: (
                subscriptionMode
                ?? BusSubscriptionMode
                .FAN_OUT
            ),

            callback,

            metadata: (
                metadata ?? {}
            ),

            createdAt: (
                new Date()
                .toISOString()
            ),
        }

        const channelSubscriptions = (
            this.subscriptions.get(
                channelId,
            )
            ?? []
        )

        channelSubscriptions.push(
            subscription,
        )

        this.subscriptions.set(
            channelId,
            channelSubscriptions,
        )

        return subscription
    }

    public unsubscribe(
        subscriptionId: string,
    ): boolean {

        for (
            const [
                channelId,
                subscriptions,
            ]
            of this.subscriptions
        ) {

            const filtered = (
                subscriptions.filter(
                    (
                        subscription,
                    ) => {

                        return (
                            subscription
                            .subscriptionId
                            !== subscriptionId
                        )
                    },
                )
            )

            if (
                filtered.length
                !== subscriptions
                .length
            ) {

                this.subscriptions.set(
                    channelId,
                    filtered,
                )

                return true
            }
        }

        return false
    }

    public async publish(
        channelId: string,
        sender: (
            CommunicationParticipant
        ),
        subject: string,
        payload: JsonObject,
        messageType?: (
            CommunicationMessageType
        ),
        priority?: (
            CommunicationPriority
        ),
        metadata?: Record<
            string,
            string
        >,
    ): Promise<
        MessageBusDispatchResult
    > {

        const startedAt = (
            performance.now()
        )

        this.totalMessages += 1

        const channel = (
            this.channels.get(
                channelId,
            )
        )

        if (
            channel === undefined
        ) {

            this.failedMessages += 1

            throw new Error(
                "Message channel not found",
            )
        }

        const matchingSubscriptions = (
            (
                this.subscriptions
                .get(
                    channelId,
                )
                ?? []
            )
            .filter(
                (
                    subscription,
                ) => {

                    return (
                        this
                        .matchesPattern(
                            subscription
                            .subjectPattern,
                            subject,
                        )
                    )
                },
            )
        )

        const recipients = (
            matchingSubscriptions
            .map(
                (
                    subscription,
                ) => {

                    return (
                        subscription
                        .participant
                    )
                },
            )
        )

        const message = (
            createCommunicationMessage(
                channel
                .channelType,
                (
                    messageType
                    ?? CommunicationMessageType
                    .EVENT
                ),
                (
                    priority
                    ?? CommunicationPriority
                    .MEDIUM
                ),
                sender,
                recipients,
                subject,
                payload,
                metadata,
            )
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

        let deliveredRecipients = 0

        let failedRecipients = 0

        try {

            message.status = (
                CommunicationStatus
                .SENT
            )

            await Promise.all(
                matchingSubscriptions
                .map(
                    async (
                        subscription,
                    ) => {

                        try {

                            await subscription
                                .callback(
                                    message,
                                )

                            const acknowledgement = (
                                createCommunicationAcknowledgement(
                                    message
                                    .messageId,
                                    subscription
                                    .participant
                                    .participantId,
                                    true,
                                )
                            )

                            envelope
                                .acknowledge(
                                    acknowledgement,
                                )

                            deliveredRecipients += 1

                        } catch (error) {

                            failedRecipients += 1

                            const acknowledgement = (
                                createCommunicationAcknowledgement(
                                    message
                                    .messageId,
                                    subscription
                                    .participant
                                    .participantId,
                                    false,
                                    {
                                        error:
                                            error instanceof Error
                                                ? error.message
                                                : "Unknown delivery failure",
                                    },
                                )
                            )

                            envelope
                                .acknowledge(
                                    acknowledgement,
                                )
                        }
                    },
                ),
            )

            message.status = (
                failedRecipients > 0
                    ? (
                        CommunicationStatus
                        .FAILED
                    )
                    : (
                        CommunicationStatus
                        .ACKNOWLEDGED
                    )
            )

            if (
                failedRecipients > 0
            ) {

                this.failedMessages += 1
            }

            else {

                this.deliveredMessages += 1
            }

            this.emit(
                "message.published",
                message,
            )

            return (
                this
                .buildDispatchResult(
                    failedRecipients
                    === 0,
                    envelope
                    .envelopeId,
                    deliveredRecipients,
                    failedRecipients,
                    performance.now()
                    - startedAt,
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
                    deliveredRecipients,
                    failedRecipients
                    + 1,
                    performance.now()
                    - startedAt,
                    {
                        error:
                            error instanceof Error
                                ? error.message
                                : "Unknown publish failure",
                    },
                )
            )
        }
    }

    public async request(
        channelId: string,
        sender: (
            CommunicationParticipant
        ),
        subject: string,
        payload: JsonObject,
        timeoutMs?: number,
    ): Promise<
        CommunicationMessage[]
    > {

        const responses: (
            CommunicationMessage[]
        ) = []

        const correlationId = (
            crypto.randomUUID()
        )

        await this.publish(
            channelId,
            sender,
            subject,
            {
                ...payload,

                correlationId,
            },
            CommunicationMessageType
            .COMMAND,
            CommunicationPriority
            .HIGH,
        )

        return (
            await new Promise(
                (
                    resolve,
                    reject,
                ) => {

                    const timeout = (
                        setTimeout(
                            () => {

                                resolve(
                                    responses,
                                )
                            },
                            timeoutMs
                            ?? 5000,
                        )
                    )

                    const listener = (
                        message: (
                            CommunicationMessage
                        ),
                    ) => {

                        if (
                            message
                            .correlationId
                            === correlationId
                        ) {

                            responses.push(
                                message,
                            )
                        }
                    }

                    this.on(
                        "message.response",
                        listener,
                    )

                    setTimeout(
                        () => {

                            this.off(
                                "message.response",
                                listener,
                            )

                            clearTimeout(
                                timeout,
                            )

                            resolve(
                                responses,
                            )
                        },
                        timeoutMs
                        ?? 5000,
                    )

                    void reject
                },
            )
        )
    }

    public metrics(
    ): MessageBusMetrics {

        const protocolMetrics = (
            this.protocol
            .metrics()
        )

        return {
            totalMessages: (
                this.totalMessages
            ),

            deliveredMessages: (
                this
                .deliveredMessages
            ),

            failedMessages: (
                this.failedMessages
            ),

            totalSubscriptions: (
                Array.from(
                    this
                    .subscriptions
                    .values(),
                )
                .reduce(
                    (
                        accumulator,
                        subscriptions,
                    ) => {

                        return (
                            accumulator
                            + subscriptions
                            .length
                        )
                    },
                    0,
                )
            ),

            activeChannels: (
                this.channels
                .size
            ),

            activeParticipants: (
                this.calculateParticipants()
            ),

            snapshot: () => {

                return {
                    totalMessages: (
                        this
                        .totalMessages
                    ),

                    deliveredMessages: (
                        this
                        .deliveredMessages
                    ),

                    failedMessages: (
                        this
                        .failedMessages
                    ),

                    totalSubscriptions: (
                        Array.from(
                            this
                            .subscriptions
                            .values(),
                        )
                        .reduce(
                            (
                                accumulator,
                                subscriptions,
                            ) => {

                                return (
                                    accumulator
                                    + subscriptions
                                    .length
                                )
                            },
                            0,
                        )
                    ),

                    activeChannels: (
                        this
                        .channels
                        .size
                    ),

                    activeParticipants: (
                        this
                        .calculateParticipants()
                    ),
                }
            },

            serialize: () => {

                return {
                    totalMessages: (
                        this
                        .totalMessages
                    ),

                    deliveredMessages: (
                        this
                        .deliveredMessages
                    ),

                    failedMessages: (
                        this
                        .failedMessages
                    ),

                    totalSubscriptions: (
                        Array.from(
                            this
                            .subscriptions
                            .values(),
                        )
                        .reduce(
                            (
                                accumulator,
                                subscriptions,
                            ) => {

                                return (
                                    accumulator
                                    + subscriptions
                                    .length
                                )
                            },
                            0,
                        )
                    ),

                    activeChannels: (
                        this
                        .channels
                        .size
                    ),

                    activeParticipants: (
                        this
                        .calculateParticipants()
                    ),

                    protocol: (
                        protocolMetrics
                        .serialize()
                    ),
                }
            },
        }
    }

    public snapshot(): JsonObject {

        return {
            busId: (
                this.busId
            ),

            status: this.status,

            totalMessages: (
                this.totalMessages
            ),

            deliveredMessages: (
                this
                .deliveredMessages
            ),

            failedMessages: (
                this.failedMessages
            ),

            activeChannels: (
                this.channels
                .size
            ),

            totalSubscriptions: (
                Array.from(
                    this
                    .subscriptions
                    .values(),
                )
                .reduce(
                    (
                        accumulator,
                        subscriptions,
                    ) => {

                        return (
                            accumulator
                            + subscriptions
                            .length
                        )
                    },
                    0,
                )
            ),

            protocol: (
                this.protocol
                .snapshot()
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

    private matchesPattern(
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

            return subject
                .startsWith(
                    pattern.slice(
                        0,
                        -1,
                    ),
                )
        }

        return false
    }

    private calculateParticipants(
    ): number {

        const participants = (
            new Set<string>()
        )

        for (
            const subscriptions
            of this.subscriptions
            .values()
        ) {

            for (
                const subscription
                of subscriptions
            ) {

                participants.add(
                    subscription
                    .participant
                    .participantId,
                )
            }
        }

        return participants
            .size
    }

    private buildDispatchResult(
        successful: boolean,
        envelopeId: string,
        deliveredRecipients: number,
        failedRecipients: number,
        latencyMs: number,
        metadata?: Record<
            string,
            string
        >,
    ): MessageBusDispatchResult {

        return {
            successful,

            envelopeId,

            deliveredRecipients,

            failedRecipients,

            latencyMs,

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

                    deliveredRecipients,

                    failedRecipients,

                    latencyMs,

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

                    deliveredRecipients,

                    failedRecipients,

                    latencyMs,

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


export function createMessageBus(
): MessageBus {

    const bus = (
        new MessageBus()
    )

    bus.activate()

    return bus
}