"use client";

import * as React from "react";

import {
  AutoCTOWebSocketClient,
  type WebSocketConnectionSnapshot,
  type WebSocketConnectionState,
  type WebSocketMessage,
  type WebSocketMessageType,
  createWebSocketClient,
  webSocketClient
} from "@/lib/ws";

export interface UseWebSocketConfiguration {
  readonly autoConnect?: boolean;

  readonly client?: AutoCTOWebSocketClient;
}

export interface UseWebSocketState<
  TPayload = unknown
> {
  readonly connected: boolean;

  readonly connectionState: WebSocketConnectionState;

  readonly messages: readonly WebSocketMessage<TPayload>[];

  readonly latestMessage?:
    | WebSocketMessage<TPayload>
    | undefined;

  readonly snapshot: WebSocketConnectionSnapshot;

  readonly deterministic: boolean;

  readonly governanceValidated: boolean;
}

export interface UseWebSocketActions {
  readonly connect: () => void;

  readonly disconnect: () => void;

  readonly clearMessages: () => void;

  readonly sendMessage: <
    TPayload = unknown
  >(
    type: WebSocketMessageType,

    payload: TPayload,

    metadata?: Record<
      string,
      string | number | boolean
    >
  ) => void;
}

export type UseWebSocketResult<
  TPayload = unknown
> = UseWebSocketState<TPayload> &
  UseWebSocketActions;

export function useWebSocket<
  TPayload = unknown
>({
  autoConnect = true,
  client = webSocketClient
}: UseWebSocketConfiguration = {}): UseWebSocketResult<TPayload> {
  const [
    connectionState,
    setConnectionState
  ] = React.useState<
    WebSocketConnectionState
  >(
    client.getConnectionState()
  );

  const [messages, setMessages] =
    React.useState<
      readonly WebSocketMessage<TPayload>[]
    >([]);

  const [
    latestMessage,
    setLatestMessage
  ] = React.useState<
    | WebSocketMessage<TPayload>
    | undefined
  >(undefined);

  const [snapshot, setSnapshot] =
    React.useState<
      WebSocketConnectionSnapshot
    >(client.snapshot());

  React.useEffect(() => {
    const unsubscribeMessages =
      client.subscribe(
        (
          message: WebSocketMessage<TPayload>
        ) => {
          setMessages(
            (previousMessages) => {
              return [
                ...previousMessages,
                message
              ];
            }
          );

          setLatestMessage(
            message
          );

          setSnapshot(
            client.snapshot()
          );
        }
      );

    const unsubscribeState =
      client.onStateChange(
        (state) => {
          setConnectionState(
            state
          );

          setSnapshot(
            client.snapshot()
          );
        }
      );

    if (autoConnect) {
      client.connect();
    }

    return (): void => {
      unsubscribeMessages();

      unsubscribeState();

      if (autoConnect) {
        client.disconnect();
      }
    };
  }, [
    autoConnect,
    client
  ]);

  const connect =
    React.useCallback((): void => {
      client.connect();

      setSnapshot(
        client.snapshot()
      );
    }, [client]);

  const disconnect =
    React.useCallback((): void => {
      client.disconnect();

      setSnapshot(
        client.snapshot()
      );
    }, [client]);

  const clearMessages =
    React.useCallback((): void => {
      setMessages([]);

      setLatestMessage(
        undefined
      );
    }, []);

  const sendMessage =
    React.useCallback(
      <
        TPayloadData = unknown
      >(
        type: WebSocketMessageType,

        payload: TPayloadData,

        metadata?: Record<
          string,
          string | number | boolean
        >
      ): void => {
        client.send(
          type,
          payload,
          metadata
        );

        setSnapshot(
          client.snapshot()
        );
      },
      [client]
    );

  return {
    connected:
      connectionState ===
      "CONNECTED",

    connectionState,

    messages,

    latestMessage,

    snapshot,

    deterministic:
      snapshot.deterministicMode,

    governanceValidated:
      snapshot.governanceValidation,

    connect,

    disconnect,

    clearMessages,

    sendMessage
  };
}

export interface UseTypedWebSocketConfiguration<
  TPayload = unknown
> extends UseWebSocketConfiguration {
  readonly filterTypes?: readonly WebSocketMessageType[];

  readonly onMessage?: (
    message: WebSocketMessage<TPayload>
  ) => void;
}

export function useTypedWebSocket<
  TPayload = unknown
>({
  filterTypes,
  onMessage,
  autoConnect = true,
  client
}: UseTypedWebSocketConfiguration<TPayload> = {}): UseWebSocketResult<TPayload> {
  const webSocket =
    useWebSocket<TPayload>({
      autoConnect,

      client
    });

  const filteredMessages =
    React.useMemo(() => {
      if (
        !filterTypes ||
        filterTypes.length === 0
      ) {
        return webSocket.messages;
      }

      return webSocket.messages.filter(
        (message) => {
          return filterTypes.includes(
            message.type
          );
        }
      );
    }, [
      filterTypes,
      webSocket.messages
    ]);

  React.useEffect(() => {
    if (
      !webSocket.latestMessage
    ) {
      return;
    }

    if (
      filterTypes &&
      filterTypes.length > 0 &&
      !filterTypes.includes(
        webSocket.latestMessage
          .type
      )
    ) {
      return;
    }

    onMessage?.(
      webSocket.latestMessage
    );
  }, [
    filterTypes,
    onMessage,
    webSocket.latestMessage
  ]);

  return {
    ...webSocket,

    messages:
      filteredMessages
  };
}

export function useDedicatedWebSocket<
  TPayload = unknown
>(
  url: string,

  configuration?: Omit<
    UseWebSocketConfiguration,
    "client"
  >
): UseWebSocketResult<TPayload> {
  const clientReference =
    React.useRef<
      AutoCTOWebSocketClient
    >();

  if (
    !clientReference.current
  ) {
    clientReference.current =
      createWebSocketClient({
        url,

        deterministicMode: true,

        governanceValidation: true
      });
  }

  return useWebSocket<TPayload>({
    ...configuration,

    client:
      clientReference.current
  });
}