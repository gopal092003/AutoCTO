import { create } from "zustand";

export type AgentExecutionStatus =
  | "IDLE"
  | "PENDING"
  | "RUNNING"
  | "COMPLETED"
  | "FAILED"
  | "ESCALATED"
  | "PAUSED"
  | "BLOCKED";

export type AgentType =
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

  readonly lastExecutionDurationMs?: number;
}

export interface AgentCapability {
  readonly id: string;

  readonly name: string;

  readonly enabled: boolean;

  readonly deterministic: boolean;

  readonly governanceValidated: boolean;

  readonly description?: string;
}

export interface AgentTask {
  readonly id: string;

  readonly title: string;

  readonly status: AgentExecutionStatus;

  readonly startedAt?: string;

  readonly completedAt?: string;

  readonly deterministic: boolean;

  readonly escalationRequired: boolean;

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;
}

export interface AgentActivity {
  readonly id: string;

  readonly timestamp: string;

  readonly title: string;

  readonly description: string;

  readonly severity:
    | "INFO"
    | "WARNING"
    | "ERROR"
    | "CRITICAL";

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;
}

export interface AgentState {
  readonly id: string;

  readonly name: string;

  readonly type: AgentType;

  readonly status: AgentExecutionStatus;

  readonly deterministic: boolean;

  readonly governanceValidated: boolean;

  readonly escalationRequired: boolean;

  readonly enabled: boolean;

  readonly currentTask?: AgentTask;

  readonly lastHeartbeat?: string;

  readonly metrics: AgentMetrics;

  readonly capabilities:
    readonly AgentCapability[];

  readonly activities:
    readonly AgentActivity[];

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;
}

export interface AgentStoreState {
  readonly agents:
    readonly AgentState[];

  readonly selectedAgentId?:
    | string
    | undefined;

  readonly deterministicMode: boolean;

  readonly governanceMode: boolean;

  readonly observabilityMode: boolean;
}

export interface AgentStoreActions {
  readonly addAgent: (
    agent: AgentState
  ) => void;

  readonly updateAgent: (
    agentId: string,

    updates: Partial<AgentState>
  ) => void;

  readonly removeAgent: (
    agentId: string
  ) => void;

  readonly clearAgents:
    () => void;

  readonly selectAgent: (
    agentId?: string
  ) => void;

  readonly setAgentStatus: (
    agentId: string,

    status: AgentExecutionStatus
  ) => void;

  readonly setCurrentTask: (
    agentId: string,

    task?: AgentTask
  ) => void;

  readonly appendActivity: (
    agentId: string,

    activity: AgentActivity
  ) => void;

  readonly updateMetrics: (
    agentId: string,

    metrics: Partial<AgentMetrics>
  ) => void;

  readonly toggleCapability: (
    agentId: string,

    capabilityId: string,

    enabled: boolean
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

  readonly getAgent: (
    agentId: string
  ) => AgentState | undefined;

  readonly getAgentsByType: (
    type: AgentType
  ) => readonly AgentState[];

  readonly snapshot: () => AgentStoreState;
}

export type AgentStore =
  AgentStoreState &
    AgentStoreActions;

const DEFAULT_METRICS: AgentMetrics =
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

    enabled:
      incomingAgent.enabled ??
      existingAgent?.enabled ??
      true,

    currentTask:
      incomingAgent.currentTask ??
      existingAgent?.currentTask,

    lastHeartbeat:
      incomingAgent.lastHeartbeat ??
      existingAgent?.lastHeartbeat,

    metrics: {
      ...DEFAULT_METRICS,

      ...existingAgent?.metrics,

      ...incomingAgent.metrics
    },

    capabilities:
      incomingAgent.capabilities ??
      existingAgent?.capabilities ??
      [],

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

export const useAgentStore =
  create<AgentStore>(
    (set, get) => {
      return {
        agents: [],

        selectedAgentId:
          undefined,

        deterministicMode: true,

        governanceMode: true,

        observabilityMode: true,

        addAgent: (
          agent
        ): void => {
          set(
            (
              state
            ) => {
              const existingAgent =
                state.agents.find(
                  (
                    currentAgent
                  ) =>
                    currentAgent.id ===
                    agent.id
                );

              if (
                existingAgent
              ) {
                return {
                  agents:
                    state.agents.map(
                      (
                        currentAgent
                      ) => {
                        if (
                          currentAgent.id !==
                          agent.id
                        ) {
                          return currentAgent;
                        }

                        return mergeAgentState(
                          currentAgent,
                          agent
                        );
                      }
                    )
                };
              }

              return {
                agents: [
                  ...state.agents,

                  mergeAgentState(
                    undefined,
                    agent
                  )
                ].sort(
                  (
                    left,
                    right
                  ) => {
                    return left.name.localeCompare(
                      right.name
                    );
                  }
                )
              };
            }
          );
        },

        updateAgent: (
          agentId,
          updates
        ): void => {
          set(
            (
              state
            ) => {
              return {
                agents:
                  state.agents.map(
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
                  )
              };
            }
          );
        },

        removeAgent: (
          agentId
        ): void => {
          set(
            (
              state
            ) => {
              return {
                agents:
                  state.agents.filter(
                    (
                      agent
                    ) => {
                      return (
                        agent.id !==
                        agentId
                      );
                    }
                  ),

                selectedAgentId:
                  state.selectedAgentId ===
                  agentId
                    ? undefined
                    : state.selectedAgentId
              };
            }
          );
        },

        clearAgents:
          (): void => {
            set({
              agents: [],

              selectedAgentId:
                undefined
            });
          },

        selectAgent: (
          selectedAgentId
        ): void => {
          set({
            selectedAgentId
          });
        },

        setAgentStatus: (
          agentId,
          status
        ): void => {
          set(
            (
              state
            ) => {
              return {
                agents:
                  state.agents.map(
                    (
                      agent
                    ) => {
                      if (
                        agent.id !==
                        agentId
                      ) {
                        return agent;
                      }

                      return {
                        ...agent,

                        status
                      };
                    }
                  )
              };
            }
          );
        },

        setCurrentTask: (
          agentId,
          currentTask
        ): void => {
          set(
            (
              state
            ) => {
              return {
                agents:
                  state.agents.map(
                    (
                      agent
                    ) => {
                      if (
                        agent.id !==
                        agentId
                      ) {
                        return agent;
                      }

                      return {
                        ...agent,

                        currentTask
                      };
                    }
                  )
              };
            }
          );
        },

        appendActivity: (
          agentId,
          activity
        ): void => {
          set(
            (
              state
            ) => {
              return {
                agents:
                  state.agents.map(
                    (
                      agent
                    ) => {
                      if (
                        agent.id !==
                        agentId
                      ) {
                        return agent;
                      }

                      return {
                        ...agent,

                        activities:
                          [
                            activity,

                            ...agent.activities
                          ].slice(
                            0,
                            250
                          )
                      };
                    }
                  )
              };
            }
          );
        },

        updateMetrics: (
          agentId,
          metrics
        ): void => {
          set(
            (
              state
            ) => {
              return {
                agents:
                  state.agents.map(
                    (
                      agent
                    ) => {
                      if (
                        agent.id !==
                        agentId
                      ) {
                        return agent;
                      }

                      return {
                        ...agent,

                        metrics:
                          {
                            ...agent.metrics,

                            ...metrics
                          }
                      };
                    }
                  )
              };
            }
          );
        },

        toggleCapability: (
          agentId,
          capabilityId,
          enabled
        ): void => {
          set(
            (
              state
            ) => {
              return {
                agents:
                  state.agents.map(
                    (
                      agent
                    ) => {
                      if (
                        agent.id !==
                        agentId
                      ) {
                        return agent;
                      }

                      return {
                        ...agent,

                        capabilities:
                          agent.capabilities.map(
                            (
                              capability
                            ) => {
                              if (
                                capability.id !==
                                capabilityId
                              ) {
                                return capability;
                              }

                              return {
                                ...capability,

                                enabled
                              };
                            }
                          )
                      };
                    }
                  )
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

        getAgent: (
          agentId
        ):
          | AgentState
          | undefined => {
          return get().agents.find(
            (
              agent
            ) =>
              agent.id ===
              agentId
          );
        },

        getAgentsByType: (
          type
        ):
          readonly AgentState[] => {
          return get().agents.filter(
            (
              agent
            ) =>
              agent.type ===
              type
          );
        },

        snapshot:
          (): AgentStoreState => {
            const state =
              get();

            return {
              agents:
                state.agents,

              selectedAgentId:
                state.selectedAgentId,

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

export default useAgentStore;