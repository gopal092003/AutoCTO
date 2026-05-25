"use client";

import * as React from "react";

import {
  useTypedWebSocket
} from "@/lib/hooks/useWebSocket";

import {
  WebSocketMessageType
} from "@/lib/ws";

export type WorkflowExecutionStatus =
  | "IDLE"
  | "PENDING"
  | "RUNNING"
  | "PAUSED"
  | "COMPLETED"
  | "FAILED"
  | "ESCALATED"
  | "ROLLED_BACK";

export type WorkflowNodeStatus =
  | "WAITING"
  | "READY"
  | "RUNNING"
  | "COMPLETED"
  | "FAILED"
  | "ESCALATED"
  | "SKIPPED";

export interface WorkflowNode {
  readonly id: string;

  readonly name: string;

  readonly agent:
    | "CEO"
    | "CTO"
    | "ENGINEER"
    | "SECURITY"
    | "DEVOPS"
    | "REVIEWER";

  readonly status: WorkflowNodeStatus;

  readonly startedAt?: string;

  readonly completedAt?: string;

  readonly deterministic: boolean;

  readonly governanceValidated: boolean;

  readonly escalationRequired: boolean;

  readonly retryCount: number;

  readonly maxRetries: number;

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;
}

export interface WorkflowEdge {
  readonly id: string;

  readonly source: string;

  readonly target: string;

  readonly deterministic: boolean;

  readonly condition?: string;
}

export interface WorkflowExecutionMetrics {
  readonly totalNodes: number;

  readonly completedNodes: number;

  readonly failedNodes: number;

  readonly escalatedNodes: number;

  readonly executionTimeMs: number;

  readonly retryCount: number;
}

export interface WorkflowState {
  readonly id: string;

  readonly name: string;

  readonly status: WorkflowExecutionStatus;

  readonly deterministic: boolean;

  readonly governanceValidated: boolean;

  readonly rollbackReady: boolean;

  readonly escalationRequired: boolean;

  readonly startedAt?: string;

  readonly completedAt?: string;

  readonly nodes: readonly WorkflowNode[];

  readonly edges: readonly WorkflowEdge[];

  readonly metrics: WorkflowExecutionMetrics;

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;
}

export interface WorkflowEventPayload {
  readonly workflowId: string;

  readonly type:
    | "WORKFLOW_STARTED"
    | "WORKFLOW_UPDATED"
    | "WORKFLOW_COMPLETED"
    | "WORKFLOW_FAILED"
    | "WORKFLOW_ESCALATED"
    | "NODE_UPDATED";

  readonly payload: Partial<WorkflowState>;

  readonly timestamp: string;
}

export interface UseWorkflowResult {
  readonly workflow?:
    | WorkflowState
    | undefined;

  readonly loading: boolean;

  readonly connected: boolean;

  readonly deterministic: boolean;

  readonly governanceValidated: boolean;

  readonly progress: number;

  readonly updateWorkflow: (
    updates: Partial<WorkflowState>
  ) => void;

  readonly updateNode: (
    nodeId: string,

    updates: Partial<WorkflowNode>
  ) => void;

  readonly resetWorkflow: () => void;
}

const DEFAULT_WORKFLOW_METRICS: WorkflowExecutionMetrics =
  {
    totalNodes: 0,

    completedNodes: 0,

    failedNodes: 0,

    escalatedNodes: 0,

    executionTimeMs: 0,

    retryCount: 0
  };

function mergeWorkflowState(
  existingWorkflow:
    | WorkflowState
    | undefined,

  incomingWorkflow: Partial<WorkflowState>
): WorkflowState {
  return {
    id:
      incomingWorkflow.id ??
      existingWorkflow?.id ??
      crypto.randomUUID(),

    name:
      incomingWorkflow.name ??
      existingWorkflow?.name ??
      "AutoCTO Workflow",

    status:
      incomingWorkflow.status ??
      existingWorkflow?.status ??
      "IDLE",

    deterministic:
      incomingWorkflow.deterministic ??
      existingWorkflow?.deterministic ??
      true,

    governanceValidated:
      incomingWorkflow.governanceValidated ??
      existingWorkflow?.governanceValidated ??
      true,

    rollbackReady:
      incomingWorkflow.rollbackReady ??
      existingWorkflow?.rollbackReady ??
      true,

    escalationRequired:
      incomingWorkflow.escalationRequired ??
      existingWorkflow?.escalationRequired ??
      false,

    startedAt:
      incomingWorkflow.startedAt ??
      existingWorkflow?.startedAt,

    completedAt:
      incomingWorkflow.completedAt ??
      existingWorkflow?.completedAt,

    nodes:
      incomingWorkflow.nodes ??
      existingWorkflow?.nodes ??
      [],

    edges:
      incomingWorkflow.edges ??
      existingWorkflow?.edges ??
      [],

    metrics: {
      ...DEFAULT_WORKFLOW_METRICS,

      ...existingWorkflow?.metrics,

      ...incomingWorkflow.metrics
    },

    metadata: {
      ...existingWorkflow?.metadata,

      ...incomingWorkflow.metadata
    }
  };
}

export function useWorkflow(
  workflowId?: string
): UseWorkflowResult {
  const [
    workflow,
    setWorkflow
  ] = React.useState<
    WorkflowState | undefined
  >(undefined);

  const [loading, setLoading] =
    React.useState<boolean>(
      true
    );

  const webSocket =
    useTypedWebSocket<WorkflowEventPayload>(
      {
        autoConnect: true,

        filterTypes: [
          WebSocketMessageType.WORKFLOW_EVENT
        ],

        onMessage: (
          message
        ) => {
          const payload =
            message.payload;

          if (
            !payload?.workflowId
          ) {
            return;
          }

          if (
            workflowId &&
            payload.workflowId !==
              workflowId
          ) {
            return;
          }

          setWorkflow(
            (
              previousWorkflow
            ) => {
              return mergeWorkflowState(
                previousWorkflow,

                {
                  ...payload.payload,

                  id:
                    payload.workflowId
                }
              );
            }
          );

          setLoading(false);
        }
      }
    );

  const progress =
    React.useMemo(() => {
      if (
        !workflow ||
        workflow.metrics
          .totalNodes === 0
      ) {
        return 0;
      }

      return Math.round(
        (
          workflow.metrics
            .completedNodes /
          workflow.metrics
            .totalNodes
        ) *
          100
      );
    }, [workflow]);

  const updateWorkflow =
    React.useCallback(
      (
        updates: Partial<WorkflowState>
      ): void => {
        setWorkflow(
          (
            previousWorkflow
          ) => {
            return mergeWorkflowState(
              previousWorkflow,

              updates
            );
          }
        );
      },
      []
    );

  const updateNode =
    React.useCallback(
      (
        nodeId: string,

        updates: Partial<WorkflowNode>
      ): void => {
        setWorkflow(
          (
            previousWorkflow
          ) => {
            if (
              !previousWorkflow
            ) {
              return previousWorkflow;
            }

            const updatedNodes =
              previousWorkflow.nodes.map(
                (node) => {
                  if (
                    node.id !==
                    nodeId
                  ) {
                    return node;
                  }

                  return {
                    ...node,

                    ...updates
                  };
                }
              );

            const completedNodes =
              updatedNodes.filter(
                (
                  node
                ) =>
                  node.status ===
                  "COMPLETED"
              ).length;

            const failedNodes =
              updatedNodes.filter(
                (
                  node
                ) =>
                  node.status ===
                  "FAILED"
              ).length;

            const escalatedNodes =
              updatedNodes.filter(
                (
                  node
                ) =>
                  node.status ===
                  "ESCALATED"
              ).length;

            return {
              ...previousWorkflow,

              nodes:
                updatedNodes,

              metrics: {
                ...previousWorkflow.metrics,

                completedNodes,

                failedNodes,

                escalatedNodes
              }
            };
          }
        );
      },
      []
    );

  const resetWorkflow =
    React.useCallback(
      (): void => {
        setWorkflow(
          undefined
        );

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
    workflow,

    loading,

    connected:
      webSocket.connected,

    deterministic:
      webSocket.deterministic,

    governanceValidated:
      webSocket.governanceValidated,

    progress,

    updateWorkflow,

    updateNode,

    resetWorkflow
  };
}