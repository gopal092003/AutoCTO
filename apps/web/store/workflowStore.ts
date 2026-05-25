import { create } from "zustand";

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

export type WorkflowAgentType =
  | "CEO"
  | "CTO"
  | "ENGINEER"
  | "SECURITY"
  | "DEVOPS"
  | "REVIEWER";

export interface WorkflowPosition {
  readonly x: number;

  readonly y: number;
}

export interface WorkflowNode {
  readonly id: string;

  readonly name: string;

  readonly description?: string;

  readonly agent:
    WorkflowAgentType;

  readonly status:
    WorkflowNodeStatus;

  readonly position:
    WorkflowPosition;

  readonly deterministic: boolean;

  readonly governanceValidated: boolean;

  readonly escalationRequired: boolean;

  readonly retryCount: number;

  readonly maxRetries: number;

  readonly startedAt?: string;

  readonly completedAt?: string;

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;
}

export interface WorkflowEdge {
  readonly id: string;

  readonly source: string;

  readonly target: string;

  readonly label?: string;

  readonly deterministic: boolean;

  readonly condition?: string;

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;
}

export interface WorkflowExecutionMetrics {
  readonly totalNodes: number;

  readonly completedNodes: number;

  readonly failedNodes: number;

  readonly escalatedNodes: number;

  readonly executionTimeMs: number;

  readonly retryCount: number;

  readonly throughputPerMinute: number;
}

export interface WorkflowExecutionLog {
  readonly id: string;

  readonly timestamp: string;

  readonly nodeId?: string;

  readonly message: string;

  readonly severity:
    | "INFO"
    | "WARNING"
    | "ERROR"
    | "CRITICAL";

  readonly deterministic: boolean;

  readonly governanceValidated: boolean;

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;
}

export interface WorkflowState {
  readonly id: string;

  readonly name: string;

  readonly description?: string;

  readonly status:
    WorkflowExecutionStatus;

  readonly deterministic: boolean;

  readonly governanceValidated: boolean;

  readonly rollbackReady: boolean;

  readonly escalationRequired: boolean;

  readonly createdAt: string;

  readonly updatedAt: string;

  readonly startedAt?: string;

  readonly completedAt?: string;

  readonly nodes:
    readonly WorkflowNode[];

  readonly edges:
    readonly WorkflowEdge[];

  readonly executionLogs:
    readonly WorkflowExecutionLog[];

  readonly metrics:
    WorkflowExecutionMetrics;

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;
}

export interface WorkflowCanvasState {
  readonly zoom: number;

  readonly position:
    WorkflowPosition;

  readonly minimapVisible: boolean;

  readonly gridVisible: boolean;

  readonly snapToGrid: boolean;
}

export interface WorkflowStoreState {
  readonly workflows:
    readonly WorkflowState[];

  readonly selectedWorkflowId?:
    | string
    | undefined;

  readonly selectedNodeId?:
    | string
    | undefined;

  readonly canvas:
    WorkflowCanvasState;

  readonly deterministicMode: boolean;

  readonly governanceMode: boolean;

  readonly observabilityMode: boolean;
}

export interface WorkflowStoreActions {
  readonly addWorkflow: (
    workflow: WorkflowState
  ) => void;

  readonly updateWorkflow: (
    workflowId: string,

    updates: Partial<WorkflowState>
  ) => void;

  readonly removeWorkflow: (
    workflowId: string
  ) => void;

  readonly clearWorkflows:
    () => void;

  readonly selectWorkflow: (
    workflowId?: string
  ) => void;

  readonly selectNode: (
    nodeId?: string
  ) => void;

  readonly addNode: (
    workflowId: string,

    node: WorkflowNode
  ) => void;

  readonly updateNode: (
    workflowId: string,

    nodeId: string,

    updates: Partial<WorkflowNode>
  ) => void;

  readonly removeNode: (
    workflowId: string,

    nodeId: string
  ) => void;

  readonly addEdge: (
    workflowId: string,

    edge: WorkflowEdge
  ) => void;

  readonly removeEdge: (
    workflowId: string,

    edgeId: string
  ) => void;

  readonly setWorkflowStatus: (
    workflowId: string,

    status: WorkflowExecutionStatus
  ) => void;

  readonly appendExecutionLog: (
    workflowId: string,

    log: WorkflowExecutionLog
  ) => void;

  readonly updateMetrics: (
    workflowId: string,

    metrics: Partial<WorkflowExecutionMetrics>
  ) => void;

  readonly updateCanvas: (
    updates: Partial<WorkflowCanvasState>
  ) => void;

  readonly setDeterministicMode: (
    enabled: boolean
  ) => void;

  readonly setGovernanceMode: (
    enabled: boolean
  ) => void;

  readonly setObservabilityMode: (
    enabled: boolean
  ) => void;

  readonly getWorkflow: (
    workflowId: string
  ) => WorkflowState | undefined;

  readonly getSelectedWorkflow:
    () => WorkflowState | undefined;

  readonly snapshot: () => WorkflowStoreState;
}

export type WorkflowStore =
  WorkflowStoreState &
    WorkflowStoreActions;

const DEFAULT_METRICS: WorkflowExecutionMetrics =
  {
    totalNodes: 0,

    completedNodes: 0,

    failedNodes: 0,

    escalatedNodes: 0,

    executionTimeMs: 0,

    retryCount: 0,

    throughputPerMinute: 0
  };

const DEFAULT_CANVAS_STATE: WorkflowCanvasState =
  {
    zoom: 1,

    position: {
      x: 0,

      y: 0
    },

    minimapVisible: true,

    gridVisible: true,

    snapToGrid: true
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
      "Untitled Workflow",

    description:
      incomingWorkflow.description ??
      existingWorkflow?.description,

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

    createdAt:
      incomingWorkflow.createdAt ??
      existingWorkflow?.createdAt ??
      new Date().toISOString(),

    updatedAt:
      incomingWorkflow.updatedAt ??
      existingWorkflow?.updatedAt ??
      new Date().toISOString(),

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

    executionLogs:
      incomingWorkflow.executionLogs ??
      existingWorkflow?.executionLogs ??
      [],

    metrics: {
      ...DEFAULT_METRICS,

      ...existingWorkflow?.metrics,

      ...incomingWorkflow.metrics
    },

    metadata: {
      ...existingWorkflow?.metadata,

      ...incomingWorkflow.metadata
    }
  };
}

export const useWorkflowStore =
  create<WorkflowStore>(
    (set, get) => {
      return {
        workflows: [],

        selectedWorkflowId:
          undefined,

        selectedNodeId:
          undefined,

        canvas:
          DEFAULT_CANVAS_STATE,

        deterministicMode: true,

        governanceMode: true,

        observabilityMode: true,

        addWorkflow: (
          workflow
        ): void => {
          set(
            (
              state
            ) => {
              const existingWorkflow =
                state.workflows.find(
                  (
                    currentWorkflow
                  ) =>
                    currentWorkflow.id ===
                    workflow.id
                );

              if (
                existingWorkflow
              ) {
                return {
                  workflows:
                    state.workflows.map(
                      (
                        currentWorkflow
                      ) => {
                        if (
                          currentWorkflow.id !==
                          workflow.id
                        ) {
                          return currentWorkflow;
                        }

                        return mergeWorkflowState(
                          currentWorkflow,
                          workflow
                        );
                      }
                    )
                };
              }

              return {
                workflows: [
                  ...state.workflows,

                  mergeWorkflowState(
                    undefined,
                    workflow
                  )
                ]
              };
            }
          );
        },

        updateWorkflow: (
          workflowId,
          updates
        ): void => {
          set(
            (
              state
            ) => {
              return {
                workflows:
                  state.workflows.map(
                    (
                      workflow
                    ) => {
                      if (
                        workflow.id !==
                        workflowId
                      ) {
                        return workflow;
                      }

                      return mergeWorkflowState(
                        workflow,
                        {
                          ...updates,

                          updatedAt:
                            new Date().toISOString()
                        }
                      );
                    }
                  )
              };
            }
          );
        },

        removeWorkflow: (
          workflowId
        ): void => {
          set(
            (
              state
            ) => {
              return {
                workflows:
                  state.workflows.filter(
                    (
                      workflow
                    ) => {
                      return (
                        workflow.id !==
                        workflowId
                      );
                    }
                  ),

                selectedWorkflowId:
                  state.selectedWorkflowId ===
                  workflowId
                    ? undefined
                    : state.selectedWorkflowId
              };
            }
          );
        },

        clearWorkflows:
          (): void => {
            set({
              workflows: [],

              selectedWorkflowId:
                undefined,

              selectedNodeId:
                undefined
            });
          },

        selectWorkflow: (
          selectedWorkflowId
        ): void => {
          set({
            selectedWorkflowId
          });
        },

        selectNode: (
          selectedNodeId
        ): void => {
          set({
            selectedNodeId
          });
        },

        addNode: (
          workflowId,
          node
        ): void => {
          set(
            (
              state
            ) => {
              return {
                workflows:
                  state.workflows.map(
                    (
                      workflow
                    ) => {
                      if (
                        workflow.id !==
                        workflowId
                      ) {
                        return workflow;
                      }

                      const updatedNodes =
                        [
                          ...workflow.nodes,

                          node
                        ];

                      return {
                        ...workflow,

                        updatedAt:
                          new Date().toISOString(),

                        nodes:
                          updatedNodes,

                        metrics:
                          {
                            ...workflow.metrics,

                            totalNodes:
                              updatedNodes.length
                          }
                      };
                    }
                  )
              };
            }
          );
        },

        updateNode: (
          workflowId,
          nodeId,
          updates
        ): void => {
          set(
            (
              state
            ) => {
              return {
                workflows:
                  state.workflows.map(
                    (
                      workflow
                    ) => {
                      if (
                        workflow.id !==
                        workflowId
                      ) {
                        return workflow;
                      }

                      const updatedNodes =
                        workflow.nodes.map(
                          (
                            node
                          ) => {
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

                      return {
                        ...workflow,

                        updatedAt:
                          new Date().toISOString(),

                        nodes:
                          updatedNodes
                      };
                    }
                  )
              };
            }
          );
        },

        removeNode: (
          workflowId,
          nodeId
        ): void => {
          set(
            (
              state
            ) => {
              return {
                workflows:
                  state.workflows.map(
                    (
                      workflow
                    ) => {
                      if (
                        workflow.id !==
                        workflowId
                      ) {
                        return workflow;
                      }

                      const filteredNodes =
                        workflow.nodes.filter(
                          (
                            node
                          ) => {
                            return (
                              node.id !==
                              nodeId
                            );
                          }
                        );

                      const filteredEdges =
                        workflow.edges.filter(
                          (
                            edge
                          ) => {
                            return (
                              edge.source !==
                                nodeId &&
                              edge.target !==
                                nodeId
                            );
                          }
                        );

                      return {
                        ...workflow,

                        updatedAt:
                          new Date().toISOString(),

                        nodes:
                          filteredNodes,

                        edges:
                          filteredEdges,

                        metrics:
                          {
                            ...workflow.metrics,

                            totalNodes:
                              filteredNodes.length
                          }
                      };
                    }
                  )
              };
            }
          );
        },

        addEdge: (
          workflowId,
          edge
        ): void => {
          set(
            (
              state
            ) => {
              return {
                workflows:
                  state.workflows.map(
                    (
                      workflow
                    ) => {
                      if (
                        workflow.id !==
                        workflowId
                      ) {
                        return workflow;
                      }

                      return {
                        ...workflow,

                        updatedAt:
                          new Date().toISOString(),

                        edges: [
                          ...workflow.edges,

                          edge
                        ]
                      };
                    }
                  )
              };
            }
          );
        },

        removeEdge: (
          workflowId,
          edgeId
        ): void => {
          set(
            (
              state
            ) => {
              return {
                workflows:
                  state.workflows.map(
                    (
                      workflow
                    ) => {
                      if (
                        workflow.id !==
                        workflowId
                      ) {
                        return workflow;
                      }

                      return {
                        ...workflow,

                        updatedAt:
                          new Date().toISOString(),

                        edges:
                          workflow.edges.filter(
                            (
                              edge
                            ) => {
                              return (
                                edge.id !==
                                edgeId
                              );
                            }
                          )
                      };
                    }
                  )
              };
            }
          );
        },

        setWorkflowStatus: (
          workflowId,
          status
        ): void => {
          set(
            (
              state
            ) => {
              return {
                workflows:
                  state.workflows.map(
                    (
                      workflow
                    ) => {
                      if (
                        workflow.id !==
                        workflowId
                      ) {
                        return workflow;
                      }

                      return {
                        ...workflow,

                        status,

                        updatedAt:
                          new Date().toISOString()
                      };
                    }
                  )
              };
            }
          );
        },

        appendExecutionLog: (
          workflowId,
          log
        ): void => {
          set(
            (
              state
            ) => {
              return {
                workflows:
                  state.workflows.map(
                    (
                      workflow
                    ) => {
                      if (
                        workflow.id !==
                        workflowId
                      ) {
                        return workflow;
                      }

                      return {
                        ...workflow,

                        executionLogs:
                          [
                            log,

                            ...workflow.executionLogs
                          ].slice(
                            0,
                            1000
                          )
                      };
                    }
                  )
              };
            }
          );
        },

        updateMetrics: (
          workflowId,
          metrics
        ): void => {
          set(
            (
              state
            ) => {
              return {
                workflows:
                  state.workflows.map(
                    (
                      workflow
                    ) => {
                      if (
                        workflow.id !==
                        workflowId
                      ) {
                        return workflow;
                      }

                      return {
                        ...workflow,

                        updatedAt:
                          new Date().toISOString(),

                        metrics:
                          {
                            ...workflow.metrics,

                            ...metrics
                          }
                      };
                    }
                  )
              };
            }
          );
        },

        updateCanvas: (
          updates
        ): void => {
          set(
            (
              state
            ) => {
              return {
                canvas: {
                  ...state.canvas,

                  ...updates,

                  position: {
                    ...state.canvas
                      .position,

                    ...updates.position
                  }
                }
              };
            }
          );
        },

        setDeterministicMode:
          (
            deterministicMode
          ): void => {
            set({
              deterministicMode
            });
          },

        setGovernanceMode:
          (
            governanceMode
          ): void => {
            set({
              governanceMode
            });
          },

        setObservabilityMode:
          (
            observabilityMode
          ): void => {
            set({
              observabilityMode
            });
          },

        getWorkflow: (
          workflowId
        ):
          | WorkflowState
          | undefined => {
          return get().workflows.find(
            (
              workflow
            ) =>
              workflow.id ===
              workflowId
          );
        },

        getSelectedWorkflow:
          ():
            | WorkflowState
            | undefined => {
            const state =
              get();

            if (
              !state.selectedWorkflowId
            ) {
              return undefined;
            }

            return state.workflows.find(
              (
                workflow
              ) =>
                workflow.id ===
                state.selectedWorkflowId
            );
          },

        snapshot:
          (): WorkflowStoreState => {
            const state =
              get();

            return {
              workflows:
                state.workflows,

              selectedWorkflowId:
                state.selectedWorkflowId,

              selectedNodeId:
                state.selectedNodeId,

              canvas:
                state.canvas,

              deterministicMode:
                state.deterministicMode,

              governanceMode:
                state.governanceMode,

              observabilityMode:
                state.observabilityMode
            };
          }
      };
    }
  );

export default useWorkflowStore;