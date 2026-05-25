"use client";

import * as React from "react";

import {
  useTypedWebSocket
} from "@/lib/hooks/useWebSocket";

import {
  WebSocketMessageType
} from "@/lib/ws";

export type AgentExecutionStatus =
  | "IDLE"
  | "PENDING"
  | "RUNNING"
  | "COMPLETED"
  | "FAILED"
  | "ESCALATED"
  | "PAUSED"
  | "BLOCKED";

export type AutoCTOAgentType =
  | "CEO"
  | "CTO"
  | "ENGINEER"
  | "SECURITY"
  | "DEVOPS"
  | "REVIEWER";

export interface AgentMetrics {
  readonly tasksCompleted: number;

  readonly activeTasks: number;

  readonly failedTasks: number;

  readonly escalations: number;

  readonly averageExecutionTimeMs: number;

  readonly uptimePercentage: number;
}

export interface AgentActivity {
  readonly id: string;

  readonly timestamp: string;

  readonly title: string;

  readonly description: string;

  readonly severity:
    | "INFO"
    | "WARNING"
    | "ERROR";

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;
}

export interface AgentState {
  readonly id: string;

  readonly name: string;

  readonly type: AutoCTOAgentType;

  readonly status: AgentExecutionStatus;

  readonly deterministic: boolean;

  readonly governanceValidated: boolean;

  readonly escalationRequired: boolean;

  readonly currentTask?: string;

  readonly lastHeartbeat?: string;

  readonly metrics: AgentMetrics;

  readonly activities: readonly AgentActivity[];

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;
}

export interface AgentEventPayload {
  readonly agentId: string;

  readonly type:
    | "REGISTERED"
    | "STATUS_UPDATED"
    | "TASK_STARTED"
    | "TASK_COMPLETED"
    | "TASK_FAILED"
    | "ESCALATED"
    | "HEARTBEAT";

  readonly payload: Partial<AgentState>;

  readonly timestamp: string;
}

export interface UseAgentsResult {
  readonly agents: readonly AgentState[];

  readonly loading: boolean;

  readonly connected: boolean;

  readonly deterministic: boolean;

  readonly governanceValidated: boolean;

  readonly getAgent: (
    agentId: string
  ) => AgentState | undefined;

  readonly updateAgent: (
    agentId: string,

    updates: Partial<AgentState>
  ) => void;

  readonly clearAgents: () => void;
}

const DEFAULT_AGENT_METRICS: AgentMetrics =
  {
    tasksCompleted: 0,

    activeTasks: 0,

    failedTasks: 0,

    escalations: 0,

    averageExecutionTimeMs: 0,

    uptimePercentage: 100
  };

function mergeAgentState(
  existingAgent:
    | AgentState
    | undefined,

  incomingAgent: Partial<AgentState>
): AgentState {
  return {
    id:
      incomingAgent.id ??
      existingAgent?.id ??
      crypto.randomUUID(),

    name:
      incomingAgent.name ??
      existingAgent?.name ??
      "Unknown Agent",

    type:
      incomingAgent.type ??
      existingAgent?.type ??
      "ENGINEER",

    status:
      incomingAgent.status ??
      existingAgent?.status ??
      "IDLE",

    deterministic:
      incomingAgent.deterministic ??
      existingAgent?.deterministic ??
      true,

    governanceValidated:
      incomingAgent.governanceValidated ??
      existingAgent?.governanceValidated ??
      true,

    escalationRequired:
      incomingAgent.escalationRequired ??
      existingAgent?.escalationRequired ??
      false,

    currentTask:
      incomingAgent.currentTask ??
      existingAgent?.currentTask,

    lastHeartbeat:
      incomingAgent.lastHeartbeat ??
      existingAgent?.lastHeartbeat,

    metrics: {
      ...DEFAULT_AGENT_METRICS,

      ...existingAgent?.metrics,

      ...incomingAgent.metrics
    },

    activities:
      incomingAgent.activities ??
      existingAgent?.activities ??
      [],

    metadata: {
      ...existingAgent?.metadata,

      ...incomingAgent.metadata
    }
  };
}

export function useAgents():
  UseAgentsResult {
  const [agents, setAgents] =
    React.useState<
      readonly AgentState[]
    >([]);

  const [loading, setLoading] =
    React.useState<boolean>(
      true
    );

  const webSocket =
    useTypedWebSocket<AgentEventPayload>(
      {
        autoConnect: true,

        filterTypes: [
          WebSocketMessageType.AGENT_EVENT,

          WebSocketMessageType.HEALTH_EVENT
        ],

        onMessage: (
          message
        ) => {
          const payload =
            message.payload;

          if (
            !payload?.agentId
          ) {
            return;
          }

          setAgents(
            (
              previousAgents
            ) => {
              const existingAgent =
                previousAgents.find(
                  (
                    agent
                  ) =>
                    agent.id ===
                    payload.agentId
                );

              const mergedAgent =
                mergeAgentState(
                  existingAgent,

                  {
                    ...payload.payload,

                    id:
                      payload.agentId,

                    lastHeartbeat:
                      payload.timestamp
                  }
                );

              const remainingAgents =
                previousAgents.filter(
                  (
                    agent
                  ) =>
                    agent.id !==
                    payload.agentId
                );

              return [
                ...remainingAgents,

                mergedAgent
              ].sort(
                (
                  left,
                  right
                ) => {
                  return left.name.localeCompare(
                    right.name
                  );
                }
              );
            }
          );

          setLoading(false);
        }
      }
    );

  const getAgent =
    React.useCallback(
      (
        agentId: string
      ):
        | AgentState
        | undefined => {
        return agents.find(
          (
            agent
          ) =>
            agent.id ===
            agentId
        );
      },
      [agents]
    );

  const updateAgent =
    React.useCallback(
      (
        agentId: string,

        updates: Partial<AgentState>
      ): void => {
        setAgents(
          (
            previousAgents
          ) => {
            return previousAgents.map(
              (
                agent
              ) => {
                if (
                  agent.id !==
                  agentId
                ) {
                  return agent;
                }

                return mergeAgentState(
                  agent,
                  updates
                );
              }
            );
          }
        );
      },
      []
    );

  const clearAgents =
    React.useCallback(
      (): void => {
        setAgents([]);

        setLoading(false);
      },
      []
    );

  React.useEffect(() => {
    if (
      webSocket.connected
    ) {
      setLoading(false);
    }
  }, [
    webSocket.connected
  ]);

  return {
    agents,

    loading,

    connected:
      webSocket.connected,

    deterministic:
      webSocket.deterministic,

    governanceValidated:
      webSocket.governanceValidated,

    getAgent,

    updateAgent,

    clearAgents
  };
}