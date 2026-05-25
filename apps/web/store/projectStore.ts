import { create } from "zustand";

export type ProjectStatus =
  | "PLANNING"
  | "ACTIVE"
  | "PAUSED"
  | "REVIEW"
  | "DEPLOYING"
  | "COMPLETED"
  | "FAILED"
  | "ESCALATED";

export type ProjectEnvironment =
  | "LOCAL"
  | "DEVELOPMENT"
  | "STAGING"
  | "PRODUCTION";

export type ProjectPriority =
  | "LOW"
  | "MEDIUM"
  | "HIGH"
  | "CRITICAL";

export interface ProjectOwner {
  readonly id: string;

  readonly name: string;

  readonly email: string;

  readonly role: string;
}

export interface ProjectMetrics {
  readonly workflowProgress: number;

  readonly completedTasks: number;

  readonly pendingTasks: number;

  readonly failedTasks: number;

  readonly activeAgents: number;

  readonly deployments: number;

  readonly escalations: number;

  readonly auditFindings: number;
}

export interface ProjectDeployment {
  readonly id: string;

  readonly environment:
    ProjectEnvironment;

  readonly version: string;

  readonly status:
    | "PENDING"
    | "DEPLOYING"
    | "SUCCESS"
    | "FAILED"
    | "ROLLED_BACK";

  readonly startedAt: string;

  readonly completedAt?: string;

  readonly deterministic: boolean;

  readonly rollbackReady: boolean;
}

export interface ProjectAuditSummary {
  readonly approved: number;

  readonly rejected: number;

  readonly escalated: number;

  readonly pending: number;

  readonly criticalFindings: number;
}

export interface ProjectState {
  readonly id: string;

  readonly name: string;

  readonly description?: string;

  readonly status: ProjectStatus;

  readonly priority: ProjectPriority;

  readonly environment:
    ProjectEnvironment;

  readonly deterministic: boolean;

  readonly governanceValidated: boolean;

  readonly escalationRequired: boolean;

  readonly rollbackReady: boolean;

  readonly createdAt: string;

  readonly updatedAt: string;

  readonly owner: ProjectOwner;

  readonly tags:
    readonly string[];

  readonly metrics: ProjectMetrics;

  readonly deployments:
    readonly ProjectDeployment[];

  readonly audit:
    ProjectAuditSummary;

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;
}

export interface ProjectStoreState {
  readonly projects:
    readonly ProjectState[];

  readonly selectedProjectId?:
    | string
    | undefined;

  readonly deterministicMode: boolean;

  readonly governanceMode: boolean;

  readonly observabilityMode: boolean;
}

export interface ProjectStoreActions {
  readonly addProject: (
    project: ProjectState
  ) => void;

  readonly updateProject: (
    projectId: string,

    updates: Partial<ProjectState>
  ) => void;

  readonly removeProject: (
    projectId: string
  ) => void;

  readonly clearProjects:
    () => void;

  readonly selectProject: (
    projectId?: string
  ) => void;

  readonly setProjectStatus: (
    projectId: string,

    status: ProjectStatus
  ) => void;

  readonly updateMetrics: (
    projectId: string,

    metrics: Partial<ProjectMetrics>
  ) => void;

  readonly addDeployment: (
    projectId: string,

    deployment: ProjectDeployment
  ) => void;

  readonly updateDeployment: (
    projectId: string,

    deploymentId: string,

    updates: Partial<ProjectDeployment>
  ) => void;

  readonly updateAuditSummary: (
    projectId: string,

    audit: Partial<ProjectAuditSummary>
  ) => void;

  readonly addTag: (
    projectId: string,

    tag: string
  ) => void;

  readonly removeTag: (
    projectId: string,

    tag: string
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

  readonly getProject: (
    projectId: string
  ) => ProjectState | undefined;

  readonly getProjectsByStatus: (
    status: ProjectStatus
  ) => readonly ProjectState[];

  readonly snapshot: () => ProjectStoreState;
}

export type ProjectStore =
  ProjectStoreState &
    ProjectStoreActions;

const DEFAULT_METRICS: ProjectMetrics =
  {
    workflowProgress: 0,

    completedTasks: 0,

    pendingTasks: 0,

    failedTasks: 0,

    activeAgents: 0,

    deployments: 0,

    escalations: 0,

    auditFindings: 0
  };

const DEFAULT_AUDIT_SUMMARY: ProjectAuditSummary =
  {
    approved: 0,

    rejected: 0,

    escalated: 0,

    pending: 0,

    criticalFindings: 0
  };

function mergeProjectState(
  existingProject:
    | ProjectState
    | undefined,

  incomingProject: Partial<ProjectState>
): ProjectState {
  return {
    id:
      incomingProject.id ??
      existingProject?.id ??
      crypto.randomUUID(),

    name:
      incomingProject.name ??
      existingProject?.name ??
      "Unnamed Project",

    description:
      incomingProject.description ??
      existingProject?.description,

    status:
      incomingProject.status ??
      existingProject?.status ??
      "PLANNING",

    priority:
      incomingProject.priority ??
      existingProject?.priority ??
      "MEDIUM",

    environment:
      incomingProject.environment ??
      existingProject?.environment ??
      "DEVELOPMENT",

    deterministic:
      incomingProject.deterministic ??
      existingProject?.deterministic ??
      true,

    governanceValidated:
      incomingProject.governanceValidated ??
      existingProject?.governanceValidated ??
      true,

    escalationRequired:
      incomingProject.escalationRequired ??
      existingProject?.escalationRequired ??
      false,

    rollbackReady:
      incomingProject.rollbackReady ??
      existingProject?.rollbackReady ??
      true,

    createdAt:
      incomingProject.createdAt ??
      existingProject?.createdAt ??
      new Date().toISOString(),

    updatedAt:
      incomingProject.updatedAt ??
      existingProject?.updatedAt ??
      new Date().toISOString(),

    owner:
      incomingProject.owner ??
      existingProject?.owner ?? {
        id:
          crypto.randomUUID(),

        name:
          "Unknown Owner",

        email:
          "unknown@autocto.dev",

        role:
          "OPERATOR"
      },

    tags:
      incomingProject.tags ??
      existingProject?.tags ??
      [],

    metrics: {
      ...DEFAULT_METRICS,

      ...existingProject?.metrics,

      ...incomingProject.metrics
    },

    deployments:
      incomingProject.deployments ??
      existingProject?.deployments ??
      [],

    audit: {
      ...DEFAULT_AUDIT_SUMMARY,

      ...existingProject?.audit,

      ...incomingProject.audit
    },

    metadata: {
      ...existingProject?.metadata,

      ...incomingProject.metadata
    }
  };
}

export const useProjectStore =
  create<ProjectStore>(
    (set, get) => {
      return {
        projects: [],

        selectedProjectId:
          undefined,

        deterministicMode: true,

        governanceMode: true,

        observabilityMode: true,

        addProject: (
          project
        ): void => {
          set(
            (
              state
            ) => {
              const existingProject =
                state.projects.find(
                  (
                    currentProject
                  ) =>
                    currentProject.id ===
                    project.id
                );

              if (
                existingProject
              ) {
                return {
                  projects:
                    state.projects.map(
                      (
                        currentProject
                      ) => {
                        if (
                          currentProject.id !==
                          project.id
                        ) {
                          return currentProject;
                        }

                        return mergeProjectState(
                          currentProject,
                          project
                        );
                      }
                    )
                };
              }

              return {
                projects: [
                  ...state.projects,

                  mergeProjectState(
                    undefined,
                    project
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

        updateProject: (
          projectId,
          updates
        ): void => {
          set(
            (
              state
            ) => {
              return {
                projects:
                  state.projects.map(
                    (
                      project
                    ) => {
                      if (
                        project.id !==
                        projectId
                      ) {
                        return project;
                      }

                      return mergeProjectState(
                        project,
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

        removeProject: (
          projectId
        ): void => {
          set(
            (
              state
            ) => {
              return {
                projects:
                  state.projects.filter(
                    (
                      project
                    ) => {
                      return (
                        project.id !==
                        projectId
                      );
                    }
                  ),

                selectedProjectId:
                  state.selectedProjectId ===
                  projectId
                    ? undefined
                    : state.selectedProjectId
              };
            }
          );
        },

        clearProjects:
          (): void => {
            set({
              projects: [],

              selectedProjectId:
                undefined
            });
          },

        selectProject: (
          selectedProjectId
        ): void => {
          set({
            selectedProjectId
          });
        },

        setProjectStatus: (
          projectId,
          status
        ): void => {
          set(
            (
              state
            ) => {
              return {
                projects:
                  state.projects.map(
                    (
                      project
                    ) => {
                      if (
                        project.id !==
                        projectId
                      ) {
                        return project;
                      }

                      return {
                        ...project,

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

        updateMetrics: (
          projectId,
          metrics
        ): void => {
          set(
            (
              state
            ) => {
              return {
                projects:
                  state.projects.map(
                    (
                      project
                    ) => {
                      if (
                        project.id !==
                        projectId
                      ) {
                        return project;
                      }

                      return {
                        ...project,

                        updatedAt:
                          new Date().toISOString(),

                        metrics:
                          {
                            ...project.metrics,

                            ...metrics
                          }
                      };
                    }
                  )
              };
            }
          );
        },

        addDeployment: (
          projectId,
          deployment
        ): void => {
          set(
            (
              state
            ) => {
              return {
                projects:
                  state.projects.map(
                    (
                      project
                    ) => {
                      if (
                        project.id !==
                        projectId
                      ) {
                        return project;
                      }

                      return {
                        ...project,

                        updatedAt:
                          new Date().toISOString(),

                        deployments:
                          [
                            deployment,

                            ...project.deployments
                          ],

                        metrics:
                          {
                            ...project.metrics,

                            deployments:
                              project.metrics
                                .deployments +
                              1
                          }
                      };
                    }
                  )
              };
            }
          );
        },

        updateDeployment: (
          projectId,
          deploymentId,
          updates
        ): void => {
          set(
            (
              state
            ) => {
              return {
                projects:
                  state.projects.map(
                    (
                      project
                    ) => {
                      if (
                        project.id !==
                        projectId
                      ) {
                        return project;
                      }

                      return {
                        ...project,

                        updatedAt:
                          new Date().toISOString(),

                        deployments:
                          project.deployments.map(
                            (
                              deployment
                            ) => {
                              if (
                                deployment.id !==
                                deploymentId
                              ) {
                                return deployment;
                              }

                              return {
                                ...deployment,

                                ...updates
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

        updateAuditSummary: (
          projectId,
          audit
        ): void => {
          set(
            (
              state
            ) => {
              return {
                projects:
                  state.projects.map(
                    (
                      project
                    ) => {
                      if (
                        project.id !==
                        projectId
                      ) {
                        return project;
                      }

                      return {
                        ...project,

                        updatedAt:
                          new Date().toISOString(),

                        audit:
                          {
                            ...project.audit,

                            ...audit
                          }
                      };
                    }
                  )
              };
            }
          );
        },

        addTag: (
          projectId,
          tag
        ): void => {
          set(
            (
              state
            ) => {
              return {
                projects:
                  state.projects.map(
                    (
                      project
                    ) => {
                      if (
                        project.id !==
                        projectId
                      ) {
                        return project;
                      }

                      if (
                        project.tags.includes(
                          tag
                        )
                      ) {
                        return project;
                      }

                      return {
                        ...project,

                        updatedAt:
                          new Date().toISOString(),

                        tags: [
                          ...project.tags,

                          tag
                        ]
                      };
                    }
                  )
              };
            }
          );
        },

        removeTag: (
          projectId,
          tag
        ): void => {
          set(
            (
              state
            ) => {
              return {
                projects:
                  state.projects.map(
                    (
                      project
                    ) => {
                      if (
                        project.id !==
                        projectId
                      ) {
                        return project;
                      }

                      return {
                        ...project,

                        updatedAt:
                          new Date().toISOString(),

                        tags:
                          project.tags.filter(
                            (
                              currentTag
                            ) => {
                              return (
                                currentTag !==
                                tag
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

        getProject: (
          projectId
        ):
          | ProjectState
          | undefined => {
          return get().projects.find(
            (
              project
            ) =>
              project.id ===
              projectId
          );
        },

        getProjectsByStatus: (
          status
        ):
          readonly ProjectState[] => {
          return get().projects.filter(
            (
              project
            ) =>
              project.status ===
              status
          );
        },

        snapshot:
          (): ProjectStoreState => {
            const state =
              get();

            return {
              projects:
                state.projects,

              selectedProjectId:
                state.selectedProjectId,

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

export default useProjectStore;