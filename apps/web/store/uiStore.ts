import { create } from "zustand";

export type ThemeMode =
  | "light"
  | "dark"
  | "system";

export type SidebarState =
  | "expanded"
  | "collapsed";

export type PanelState =
  | "open"
  | "closed";

export interface ToastNotification {
  readonly id: string;

  readonly title: string;

  readonly description?: string;

  readonly variant:
    | "info"
    | "success"
    | "warning"
    | "danger";

  readonly createdAt: string;

  readonly durationMs?: number;

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;
}

export interface ModalState {
  readonly id: string;

  readonly open: boolean;

  readonly title?: string;

  readonly description?: string;

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;
}

export interface CommandPaletteState {
  readonly open: boolean;

  readonly query: string;
}

export interface WorkflowCanvasState {
  readonly zoom: number;

  readonly minimapVisible: boolean;

  readonly gridVisible: boolean;

  readonly snapToGrid: boolean;
}

export interface DashboardPreferences {
  readonly compactMode: boolean;

  readonly animationsEnabled: boolean;

  readonly telemetryVisible: boolean;

  readonly auditSidebarVisible: boolean;

  readonly deterministicIndicators: boolean;
}

export interface UIState {
  readonly theme: ThemeMode;

  readonly sidebarState: SidebarState;

  readonly commandPalette:
    CommandPaletteState;

  readonly workflowPanel:
    PanelState;

  readonly auditPanel:
    PanelState;

  readonly deploymentPanel:
    PanelState;

  readonly workflowCanvas:
    WorkflowCanvasState;

  readonly preferences:
    DashboardPreferences;

  readonly activeModal?:
    | ModalState
    | undefined;

  readonly toasts:
    readonly ToastNotification[];

  readonly deterministicMode: boolean;

  readonly governanceMode: boolean;

  readonly observabilityMode: boolean;
}

export interface UIStoreActions {
  readonly setTheme: (
    theme: ThemeMode
  ) => void;

  readonly toggleSidebar:
    () => void;

  readonly setSidebarState: (
    state: SidebarState
  ) => void;

  readonly openCommandPalette:
    () => void;

  readonly closeCommandPalette:
    () => void;

  readonly setCommandPaletteQuery: (
    query: string
  ) => void;

  readonly setWorkflowPanelState: (
    state: PanelState
  ) => void;

  readonly setAuditPanelState: (
    state: PanelState
  ) => void;

  readonly setDeploymentPanelState: (
    state: PanelState
  ) => void;

  readonly updateWorkflowCanvas: (
    updates: Partial<WorkflowCanvasState>
  ) => void;

  readonly updatePreferences: (
    updates: Partial<DashboardPreferences>
  ) => void;

  readonly openModal: (
    modal: Omit<
      ModalState,
      "open"
    >
  ) => void;

  readonly closeModal:
    () => void;

  readonly pushToast: (
    toast: Omit<
      ToastNotification,
      "id" | "createdAt"
    >
  ) => void;

  readonly removeToast: (
    toastId: string
  ) => void;

  readonly clearToasts:
    () => void;

  readonly setDeterministicMode: (
    enabled: boolean
  ) => void;

  readonly setGovernanceMode: (
    enabled: boolean
  ) => void;

  readonly setObservabilityMode: (
    enabled: boolean
  ) => void;

  readonly snapshot: () => UIState;
}

export type UIStore = UIState &
  UIStoreActions;

const INITIAL_STATE: UIState =
  {
    theme: "dark",

    sidebarState:
      "expanded",

    commandPalette: {
      open: false,

      query: ""
    },

    workflowPanel:
      "open",

    auditPanel: "open",

    deploymentPanel:
      "open",

    workflowCanvas: {
      zoom: 1,

      minimapVisible: true,

      gridVisible: true,

      snapToGrid: true
    },

    preferences: {
      compactMode: false,

      animationsEnabled: true,

      telemetryVisible: true,

      auditSidebarVisible: true,

      deterministicIndicators: true
    },

    activeModal:
      undefined,

    toasts: [],

    deterministicMode: true,

    governanceMode: true,

    observabilityMode: true
  };

export const useUIStore =
  create<UIStore>(
    (set, get) => {
      return {
        ...INITIAL_STATE,

        setTheme: (
          theme
        ): void => {
          set({
            theme
          });
        },

        toggleSidebar:
          (): void => {
            set(
              (
                state
              ) => {
                return {
                  sidebarState:
                    state.sidebarState ===
                    "expanded"
                      ? "collapsed"
                      : "expanded"
                };
              }
            );
          },

        setSidebarState: (
          sidebarState
        ): void => {
          set({
            sidebarState
          });
        },

        openCommandPalette:
          (): void => {
            set(
              (
                state
              ) => {
                return {
                  commandPalette:
                    {
                      ...state.commandPalette,

                      open: true
                    }
                };
              }
            );
          },

        closeCommandPalette:
          (): void => {
            set({
              commandPalette:
                {
                  open: false,

                  query: ""
                }
            });
          },

        setCommandPaletteQuery:
          (
            query
          ): void => {
            set(
              (
                state
              ) => {
                return {
                  commandPalette:
                    {
                      ...state.commandPalette,

                      query
                    }
                };
              }
            );
          },

        setWorkflowPanelState:
          (
            workflowPanel
          ): void => {
            set({
              workflowPanel
            });
          },

        setAuditPanelState:
          (
            auditPanel
          ): void => {
            set({
              auditPanel
            });
          },

        setDeploymentPanelState:
          (
            deploymentPanel
          ): void => {
            set({
              deploymentPanel
            });
          },

        updateWorkflowCanvas:
          (
            updates
          ): void => {
            set(
              (
                state
              ) => {
                return {
                  workflowCanvas:
                    {
                      ...state.workflowCanvas,

                      ...updates
                    }
                };
              }
            );
          },

        updatePreferences:
          (
            updates
          ): void => {
            set(
              (
                state
              ) => {
                return {
                  preferences:
                    {
                      ...state.preferences,

                      ...updates
                    }
                };
              }
            );
          },

        openModal: (
          modal
        ): void => {
          set({
            activeModal:
              {
                ...modal,

                open: true
              }
          });
        },

        closeModal:
          (): void => {
            set({
              activeModal:
                undefined
            });
          },

        pushToast: (
          toast
        ): void => {
          const createdToast: ToastNotification =
            {
              id:
                crypto.randomUUID(),

              createdAt:
                new Date().toISOString(),

              durationMs:
                toast.durationMs ??
                5000,

              ...toast
            };

          set(
            (
              state
            ) => {
              return {
                toasts: [
                  ...state.toasts,

                  createdToast
                ]
              };
            }
          );
        },

        removeToast: (
          toastId
        ): void => {
          set(
            (
              state
            ) => {
              return {
                toasts:
                  state.toasts.filter(
                    (
                      toast
                    ) => {
                      return (
                        toast.id !==
                        toastId
                      );
                    }
                  )
              };
            }
          );
        },

        clearToasts:
          (): void => {
            set({
              toasts: []
            });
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

        snapshot:
          (): UIState => {
            const state =
              get();

            return {
              theme:
                state.theme,

              sidebarState:
                state.sidebarState,

              commandPalette:
                state.commandPalette,

              workflowPanel:
                state.workflowPanel,

              auditPanel:
                state.auditPanel,

              deploymentPanel:
                state.deploymentPanel,

              workflowCanvas:
                state.workflowCanvas,

              preferences:
                state.preferences,

              activeModal:
                state.activeModal,

              toasts:
                state.toasts,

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

export default useUIStore;