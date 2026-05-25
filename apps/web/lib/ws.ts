import pino from "pino";

export enum WebSocketConnectionState {
  IDLE = "IDLE",

  CONNECTING = "CONNECTING",

  CONNECTED = "CONNECTED",

  DISCONNECTED = "DISCONNECTED",

  RECONNECTING = "RECONNECTING",

  FAILED = "FAILED"
}

export enum WebSocketMessageType {
  AGENT_EVENT = "AGENT_EVENT",

  WORKFLOW_EVENT = "WORKFLOW_EVENT",

  AUDIT_EVENT = "AUDIT_EVENT",

  DEPLOYMENT_EVENT = "DEPLOYMENT_EVENT",

  GOVERNANCE_EVENT = "GOVERNANCE_EVENT",

  ESCALATION_EVENT = "ESCALATION_EVENT",

  HEALTH_EVENT = "HEALTH_EVENT",

  SYSTEM_EVENT = "SYSTEM_EVENT",

  HEARTBEAT = "HEARTBEAT"
}

export interface WebSocketMessage<
  TPayload = unknown
> {
  readonly id: string;

  readonly type: WebSocketMessageType;

  readonly timestamp: string;

  readonly payload: TPayload;

  readonly deterministic: boolean;

  readonly governanceValidated: boolean;

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;
}

export interface WebSocketClientConfiguration {
  readonly url: string;

  readonly reconnectIntervalMs?: number;

  readonly maxReconnectAttempts?: number;

  readonly deterministicMode?: boolean;

  readonly governanceValidation?: boolean;

  readonly protocols?: string[];
}

export interface WebSocketConnectionSnapshot {
  readonly state: WebSocketConnectionState;

  readonly reconnectAttempts: number;

  readonly lastConnectedAt?: string;

  readonly lastDisconnectedAt?: string;

  readonly deterministicMode: boolean;

  readonly governanceValidation: boolean;
}

export type WebSocketMessageHandler =
  <TPayload = unknown>(
    message: WebSocketMessage<TPayload>
  ) => void;

export type WebSocketStateHandler =
  (
    state: WebSocketConnectionState
  ) => void;

const logger = pino({
  name: "autocto-web-ws",

  level:
    process.env.LOG_LEVEL ?? "info"
});

export class AutoCTOWebSocketClient {
  private socket:
    | WebSocket
    | null = null;

  private readonly configuration: WebSocketClientConfiguration;

  private connectionState: WebSocketConnectionState =
    WebSocketConnectionState.IDLE;

  private reconnectAttempts = 0;

  private reconnectTimeout:
    | ReturnType<typeof setTimeout>
    | undefined;

  private lastConnectedAt?:
    string;

  private lastDisconnectedAt?:
    string;

  private readonly messageHandlers =
    new Set<WebSocketMessageHandler>();

  private readonly stateHandlers =
    new Set<WebSocketStateHandler>();

  public constructor(
    configuration: WebSocketClientConfiguration
  ) {
    this.configuration =
      configuration;
  }

  public connect(): void {
    if (
      this.socket &&
      (
        this.socket.readyState ===
          WebSocket.OPEN ||
        this.socket.readyState ===
          WebSocket.CONNECTING
      )
    ) {
      logger.warn({
        event:
          "ws.connect.skipped",

        reason:
          "socket_already_active"
      });

      return;
    }

    this.updateConnectionState(
      this.reconnectAttempts > 0
        ? WebSocketConnectionState.RECONNECTING
        : WebSocketConnectionState.CONNECTING
    );

    logger.info({
      event:
        "ws.connect.started",

      url:
        this.configuration.url,

      reconnectAttempts:
        this.reconnectAttempts
    });

    this.socket =
      new WebSocket(
        this.configuration.url,
        this.configuration
          .protocols
      );

    this.socket.onopen =
      (): void => {
        this.reconnectAttempts = 0;

        this.lastConnectedAt =
          new Date().toISOString();

        this.updateConnectionState(
          WebSocketConnectionState.CONNECTED
        );

        logger.info({
          event:
            "ws.connect.completed",

          connectedAt:
            this.lastConnectedAt
        });
      };

    this.socket.onmessage =
      (
        event: MessageEvent<string>
      ): void => {
        this.handleMessage(
          event.data
        );
      };

    this.socket.onerror =
      (
        event: Event
      ): void => {
        logger.error({
          event:
            "ws.connection.error",

          details:
            event.type
        });

        this.updateConnectionState(
          WebSocketConnectionState.FAILED
        );
      };

    this.socket.onclose =
      (): void => {
        this.lastDisconnectedAt =
          new Date().toISOString();

        logger.warn({
          event:
            "ws.connection.closed",

          reconnectAttempts:
            this.reconnectAttempts
        });

        this.updateConnectionState(
          WebSocketConnectionState.DISCONNECTED
        );

        this.scheduleReconnect();
      };
  }

  public disconnect(): void {
    logger.info({
      event:
        "ws.disconnect.started"
    });

    if (
      this.reconnectTimeout
    ) {
      clearTimeout(
        this.reconnectTimeout
      );
    }

    this.socket?.close();

    this.socket = null;

    this.updateConnectionState(
      WebSocketConnectionState.DISCONNECTED
    );

    logger.info({
      event:
        "ws.disconnect.completed"
    });
  }

  public send<
    TPayload = unknown
  >(
    type: WebSocketMessageType,

    payload: TPayload,

    metadata?: Record<
      string,
      string | number | boolean
    >
  ): void {
    if (
      !this.socket ||
      this.socket.readyState !==
        WebSocket.OPEN
    ) {
      logger.error({
        event:
          "ws.send.failed",

        reason:
          "socket_not_connected"
      });

      return;
    }

    const message: WebSocketMessage<TPayload> =
      {
        id:
          crypto.randomUUID(),

        type,

        timestamp:
          new Date().toISOString(),

        payload,

        deterministic:
          this.configuration
            .deterministicMode !==
          false,

        governanceValidated:
          this.configuration
            .governanceValidation !==
          false,

        metadata
      };

    logger.info({
      event:
        "ws.send.message",

      type:
        message.type,

      messageId:
        message.id
    });

    this.socket.send(
      JSON.stringify(message)
    );
  }

  public subscribe(
    handler: WebSocketMessageHandler
  ): () => void {
    this.messageHandlers.add(
      handler
    );

    return (): void => {
      this.messageHandlers.delete(
        handler
      );
    };
  }

  public onStateChange(
    handler: WebSocketStateHandler
  ): () => void {
    this.stateHandlers.add(
      handler
    );

    return (): void => {
      this.stateHandlers.delete(
        handler
      );
    };
  }

  public getConnectionState():
    WebSocketConnectionState {
    return this.connectionState;
  }

  public snapshot():
    WebSocketConnectionSnapshot {
    return {
      state:
        this.connectionState,

      reconnectAttempts:
        this.reconnectAttempts,

      lastConnectedAt:
        this.lastConnectedAt,

      lastDisconnectedAt:
        this.lastDisconnectedAt,

      deterministicMode:
        this.configuration
          .deterministicMode !==
        false,

      governanceValidation:
        this.configuration
          .governanceValidation !==
        false
    };
  }

  private handleMessage(
    rawMessage: string
  ): void {
    try {
      const parsedMessage =
        JSON.parse(
          rawMessage
        ) as WebSocketMessage;

      logger.debug({
        event:
          "ws.message.received",

        type:
          parsedMessage.type,

        messageId:
          parsedMessage.id
      });

      for (const handler of this
        .messageHandlers) {
        handler(
          parsedMessage
        );
      }
    } catch (error) {
      logger.error({
        event:
          "ws.message.parse_failed",

        error
      });
    }
  }

  private scheduleReconnect():
    void {
    const maxReconnectAttempts =
      this.configuration
        .maxReconnectAttempts ??
      10;

    if (
      this.reconnectAttempts >=
      maxReconnectAttempts
    ) {
      logger.error({
        event:
          "ws.reconnect.exhausted",

        reconnectAttempts:
          this.reconnectAttempts
      });

      this.updateConnectionState(
        WebSocketConnectionState.FAILED
      );

      return;
    }

    this.reconnectAttempts += 1;

    const reconnectIntervalMs =
      (
        this.configuration
          .reconnectIntervalMs ??
        3000
      ) *
      this.reconnectAttempts;

    logger.warn({
      event:
        "ws.reconnect.scheduled",

      reconnectAttempts:
        this.reconnectAttempts,

      reconnectIntervalMs
    });

    this.reconnectTimeout =
      setTimeout(() => {
        this.connect();
      }, reconnectIntervalMs);
  }

  private updateConnectionState(
    state: WebSocketConnectionState
  ): void {
    this.connectionState =
      state;

    for (const handler of this
      .stateHandlers) {
      handler(state);
    }
  }
}

export const webSocketClient =
  new AutoCTOWebSocketClient({
    url:
      process.env
        .NEXT_PUBLIC_WS_URL ??
      "ws://localhost:3001/ws",

    reconnectIntervalMs:
      3000,

    maxReconnectAttempts:
      10,

    deterministicMode: true,

    governanceValidation: true
  });

export function createWebSocketClient(
  configuration: WebSocketClientConfiguration
): AutoCTOWebSocketClient {
  return new AutoCTOWebSocketClient(
    configuration
  );
}