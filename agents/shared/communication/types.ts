import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"


export enum CommunicationChannelType {

    DIRECT = "direct",

    BROADCAST = "broadcast",

    REQUEST_RESPONSE = (
        "request_response"
    ),

    EVENT_STREAM = (
        "event_stream"
    ),

    WORKFLOW = "workflow",
}


export enum CommunicationMessageType {

    COMMAND = "command",

    EVENT = "event",

    RESPONSE = "response",

    ERROR = "error",

    HEARTBEAT = "heartbeat",

    NOTIFICATION = "notification",
}


export enum CommunicationPriority {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export enum CommunicationStatus {

    PENDING = "pending",

    QUEUED = "queued",

    SENT = "sent",

    RECEIVED = "received",

    ACKNOWLEDGED = "acknowledged",

    FAILED = "failed",

    EXPIRED = "expired",
}


export interface CommunicationParticipant {

    participantId: string

    participantType: string

    tenantId: string

    organizationId: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface CommunicationMessage
    extends SnapshotSerializable {

    messageId: string

    correlationId: string

    channelType: (
        CommunicationChannelType
    )

    messageType: (
        CommunicationMessageType
    )

    priority: (
        CommunicationPriority
    )

    status: (
        CommunicationStatus
    )

    sender: (
        CommunicationParticipant
    )

    recipients: (
        CommunicationParticipant[]
    )

    subject: string

    payload: JsonObject

    metadata: Record<
        string,
        string
    >

    expiresAt?: string

    createdAt: string

    updatedAt: string
}


export interface CommunicationAcknowledgement
    extends SnapshotSerializable {

    acknowledgementId: string

    messageId: string

    participantId: string

    successful: boolean

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface CommunicationChannel
    extends SnapshotSerializable {

    channelId: string

    channelName: string

    channelType: (
        CommunicationChannelType
    )

    participants: (
        CommunicationParticipant[]
    )

    metadata: Record<
        string,
        string
    >

    createdAt: string

    updatedAt: string
}


export interface CommunicationMetrics
    extends SnapshotSerializable {

    totalMessages: number

    sentMessages: number

    receivedMessages: number

    failedMessages: number

    acknowledgedMessages: number

    activeChannels: number
}


export class CommunicationEnvelope
    implements SnapshotSerializable {

    public readonly envelopeId: string

    public readonly message: (
        CommunicationMessage
    )

    public readonly acknowledgements: (
        CommunicationAcknowledgement[]
    )

    public readonly createdAt: string

    public constructor(
        message: (
            CommunicationMessage
        ),
    ) {

        this.envelopeId = (
            crypto.randomUUID()
        )

        this.message = message

        this.acknowledgements = []

        this.createdAt = (
            new Date()
            .toISOString()
        )
    }

    public acknowledge(
        acknowledgement: (
            CommunicationAcknowledgement
        ),
    ): void {

        this.acknowledgements
            .push(
                acknowledgement,
            )

        this.message.status = (
            CommunicationStatus
            .ACKNOWLEDGED
        )

        this.message.updatedAt = (
            new Date()
            .toISOString()
        )
    }

    public snapshot(): JsonObject {

        return {
            envelopeId: (
                this.envelopeId
            ),

            message: (
                this.message
                .snapshot()
            ),

            acknowledgements: (
                this
                .acknowledgements
                .map(
                    (
                        acknowledgement,
                    ) => {

                        return (
                            acknowledgement
                            .snapshot()
                        )
                    },
                )
            ),

            createdAt: (
                this.createdAt
            ),
        }
    }

    public serialize(): JsonObject {

        return {
            envelopeId: (
                this.envelopeId
            ),

            message: (
                this.message
                .serialize()
            ),

            acknowledgements: (
                this
                .acknowledgements
                .map(
                    (
                        acknowledgement,
                    ) => {

                        return (
                            acknowledgement
                            .serialize()
                        )
                    },
                )
            ),

            createdAt: (
                this.createdAt
            ),
        }
    }
}


export function createCommunicationParticipant(
    participantType: string,
    tenantId: string,
    organizationId: string,
    metadata?: Record<
        string,
        string
    >,
): CommunicationParticipant {

    return {
        participantId: (
            crypto.randomUUID()
        ),

        participantType,

        tenantId,

        organizationId,

        metadata: (
            metadata ?? {}
        ),

        createdAt: (
            new Date()
            .toISOString()
        ),
    }
}


export function createCommunicationMessage(
    channelType: (
        CommunicationChannelType
    ),
    messageType: (
        CommunicationMessageType
    ),
    priority: (
        CommunicationPriority
    ),
    sender: (
        CommunicationParticipant
    ),
    recipients: (
        CommunicationParticipant[]
    ),
    subject: string,
    payload: JsonObject,
    metadata?: Record<
        string,
        string
    >,
    expiresAt?: string,
): CommunicationMessage {

    const timestamp = (
        new Date()
        .toISOString()
    )

    return {
        messageId: (
            crypto.randomUUID()
        ),

        correlationId: (
            crypto.randomUUID()
        ),

        channelType,

        messageType,

        priority,

        status: (
            CommunicationStatus
            .PENDING
        ),

        sender,

        recipients,

        subject,

        payload,

        metadata: (
            metadata ?? {}
        ),

        expiresAt,

        createdAt: timestamp,

        updatedAt: timestamp,

        snapshot: () => {

            return {
                messageId: (
                    message.messageId
                ),

                correlationId: (
                    message
                    .correlationId
                ),

                channelType,

                messageType,

                priority,

                status: (
                    message.status
                ),

                sender: (
                    sender
                    .participantId
                ),

                recipientCount: (
                    recipients
                    .length
                ),

                subject,

                metadata: (
                    metadata
                    ?? {}
                ),

                expiresAt,

                createdAt: timestamp,

                updatedAt: (
                    message
                    .updatedAt
                ),
            }
        },

        serialize: () => {

            return {
                messageId: (
                    message.messageId
                ),

                correlationId: (
                    message
                    .correlationId
                ),

                channelType,

                messageType,

                priority,

                status: (
                    message.status
                ),

                sender,

                recipients,

                subject,

                payload,

                metadata: (
                    metadata
                    ?? {}
                ),

                expiresAt,

                createdAt: timestamp,

                updatedAt: (
                    message
                    .updatedAt
                ),
            }
        },
    }

    const message: (
        CommunicationMessage
    ) = {} as CommunicationMessage
}


export function createCommunicationAcknowledgement(
    messageId: string,
    participantId: string,
    successful: boolean,
    metadata?: Record<
        string,
        string
    >,
): CommunicationAcknowledgement {

    const timestamp = (
        new Date()
        .toISOString()
    )

    return {
        acknowledgementId: (
            crypto.randomUUID()
        ),

        messageId,

        participantId,

        successful,

        metadata: (
            metadata ?? {}
        ),

        createdAt: timestamp,

        snapshot: () => {

            return {
                acknowledgementId: (
                    acknowledgement
                    .acknowledgementId
                ),

                messageId,

                participantId,

                successful,

                metadata: (
                    metadata
                    ?? {}
                ),

                createdAt: timestamp,
            }
        },

        serialize: () => {

            return {
                acknowledgementId: (
                    acknowledgement
                    .acknowledgementId
                ),

                messageId,

                participantId,

                successful,

                metadata: (
                    metadata
                    ?? {}
                ),

                createdAt: timestamp,
            }
        },
    }

    const acknowledgement: (
        CommunicationAcknowledgement
    ) = (
        {} as CommunicationAcknowledgement
    )
}


export function createCommunicationChannel(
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

    const timestamp = (
        new Date()
        .toISOString()
    )

    return {
        channelId: (
            crypto.randomUUID()
        ),

        channelName,

        channelType,

        participants: (
            participants ?? []
        ),

        metadata: (
            metadata ?? {}
        ),

        createdAt: timestamp,

        updatedAt: timestamp,

        snapshot: () => {

            return {
                channelId: (
                    channel
                    .channelId
                ),

                channelName,

                channelType,

                participantCount: (
                    (
                        participants
                        ?? []
                    ).length
                ),

                metadata: (
                    metadata
                    ?? {}
                ),

                createdAt: timestamp,

                updatedAt: (
                    channel
                    .updatedAt
                ),
            }
        },

        serialize: () => {

            return {
                channelId: (
                    channel
                    .channelId
                ),

                channelName,

                channelType,

                participants: (
                    participants
                    ?? []
                ),

                metadata: (
                    metadata
                    ?? {}
                ),

                createdAt: timestamp,

                updatedAt: (
                    channel
                    .updatedAt
                ),
            }
        },
    }

    const channel: (
        CommunicationChannel
    ) = (
        {} as CommunicationChannel
    )
}


export function createCommunicationEnvelope(
    message: (
        CommunicationMessage
    ),
): CommunicationEnvelope {

    return (
        new CommunicationEnvelope(
            message,
        )
    )
}