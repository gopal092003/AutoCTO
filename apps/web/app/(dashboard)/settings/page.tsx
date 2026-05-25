"use client";

import * as React from "react";

import {
  AlertTriangle,
  Bell,
  CheckCircle2,
  Database,
  Eye,
  Globe,
  LockKeyhole,
  RefreshCcw,
  Save,
  ShieldCheck,
  Sparkles,
  Workflow
} from "lucide-react";

import {
  cn
} from "@/lib/utils";

import {
  Badge
} from "@/components/common/Badge";

import {
  Button
} from "@/components/common/Button";

interface RuntimeSettingsState {
  readonly deterministicExecution: boolean;

  readonly governanceValidation: boolean;

  readonly escalationWorkflows: boolean;

  readonly rollbackProtection: boolean;

  readonly observabilityTracing: boolean;

  readonly auditRetention: boolean;

  readonly deploymentApprovals: boolean;

  readonly policyAsCode: boolean;
}

interface NotificationSettingsState {
  readonly workflowFailures: boolean;

  readonly escalationAlerts: boolean;

  readonly deploymentEvents: boolean;

  readonly auditReports: boolean;

  readonly securityFindings: boolean;
}

interface PlatformSettingsState {
  readonly organizationName: string;

  readonly defaultEnvironment: string;

  readonly retentionDays: number;

  readonly maxWorkflowRetries: number;
}

const GOVERNANCE_CONTROLS = [
  "ExecutionPolicyEngine enforcement",

  "Guardrail validation synchronization",

  "Deterministic orchestration execution",

  "Rollback compatibility preservation",

  "Immutable audit traceability",

  "Policy-driven escalation handling"
];

export default function SettingsPage():
  React.ReactElement {
  const [
    runtimeSettings,
    setRuntimeSettings
  ] = React.useState<RuntimeSettingsState>(
    {
      deterministicExecution: true,

      governanceValidation: true,

      escalationWorkflows: true,

      rollbackProtection: true,

      observabilityTracing: true,

      auditRetention: true,

      deploymentApprovals: true,

      policyAsCode: true
    }
  );

  const [
    notificationSettings,
    setNotificationSettings
  ] = React.useState<NotificationSettingsState>(
    {
      workflowFailures: true,

      escalationAlerts: true,

      deploymentEvents: true,

      auditReports: true,

      securityFindings: true
    }
  );

  const [
    platformSettings,
    setPlatformSettings
  ] = React.useState<PlatformSettingsState>(
    {
      organizationName:
        "AutoCTO Enterprise",

      defaultEnvironment:
        "staging",

      retentionDays: 365,

      maxWorkflowRetries: 3
    }
  );

  const [
    isSaving,
    setIsSaving
  ] = React.useState<boolean>(
    false
  );

  const [
    saveMessage,
    setSaveMessage
  ] = React.useState<
    string | null
  >(null);

  const handleRuntimeToggle =
    React.useCallback(
      (
        key: keyof RuntimeSettingsState
      ): void => {
        setRuntimeSettings(
          (
            previousState
          ) => {
            return {
              ...previousState,

              [key]:
                !previousState[
                  key
                ]
            };
          }
        );
      },
      []
    );

  const handleNotificationToggle =
    React.useCallback(
      (
        key: keyof NotificationSettingsState
      ): void => {
        setNotificationSettings(
          (
            previousState
          ) => {
            return {
              ...previousState,

              [key]:
                !previousState[
                  key
                ]
            };
          }
        );
      },
      []
    );

  const handlePlatformChange =
    React.useCallback(
      (
        event: React.ChangeEvent<
          HTMLInputElement | HTMLSelectElement
        >
      ): void => {
        const {
          name,
          value
        } = event.target;

        setPlatformSettings(
          (
            previousState
          ) => {
            return {
              ...previousState,

              [name]:
                name ===
                  "retentionDays" ||
                name ===
                  "maxWorkflowRetries"
                  ? Number(
                      value
                    )
                  : value
            };
          }
        );
      },
      []
    );

  const handleSave =
    React.useCallback(
      async (): Promise<void> => {
        setIsSaving(
          true
        );

        setSaveMessage(
          null
        );

        try {
          await new Promise(
            (
              resolve
            ) => {
              setTimeout(
                resolve,
                1400
              );
            }
          );

          setSaveMessage(
            "Governance-aware configuration successfully synchronized with deterministic runtime controls."
          );
        } catch (
          error
        ) {
          console.error(
            "[AutoCTO][Settings]",
            error
          );

          setSaveMessage(
            "Configuration synchronization encountered a governance validation failure."
          );
        } finally {
          setIsSaving(
            false
          );
        }
      },
      []
    );

  return (
    <div
      className={cn(
        "flex flex-col gap-8"
      )}
    >
      <section
        className={cn(
          "rounded-[36px] border border-border bg-card/60 p-8 backdrop-blur-sm"
        )}
      >
        <div
          className={cn(
            "flex flex-col gap-8 xl:flex-row xl:items-center xl:justify-between"
          )}
        >
          <div
            className={cn(
              "max-w-4xl space-y-5"
            )}
          >
            <div
              className={cn(
                "flex flex-wrap items-center gap-3"
              )}
            >
              <Badge variant="success">
                Governance Active
              </Badge>

              <Badge variant="outline">
                Runtime Settings
              </Badge>

              <Badge variant="terminal">
                Deterministic Controls
              </Badge>
            </div>

            <div>
              <h1
                className={cn(
                  "text-4xl font-black tracking-tight"
                )}
              >
                Enterprise orchestration settings
              </h1>

              <p
                className={cn(
                  "mt-4 text-sm leading-8 text-muted-foreground sm:text-base"
                )}
              >
                Configure deterministic workflow execution,
                governance enforcement, escalation handling,
                audit retention, deployment approvals,
                observability synchronization, and operational
                resilience controls for AutoCTO runtime
                orchestration.
              </p>
            </div>
          </div>

          <div
            className={cn(
              "grid grid-cols-2 gap-4 sm:grid-cols-4"
            )}
          >
            {[
              {
                label:
                  "Policies",

                value:
                  "VALIDATED"
              },

              {
                label:
                  "Audit State",

                value:
                  "ACTIVE"
              },

              {
                label:
                  "Runtime",

                value:
                  "SECURE"
              },

              {
                label:
                  "Escalations",

                value:
                  "READY"
              }
            ].map(
              (
                item
              ) => {
                return (
                  <div
                    key={
                      item.label
                    }
                    className={cn(
                      "rounded-2xl border border-border bg-background/50 px-5 py-5 text-center"
                    )}
                  >
                    <div
                      className={cn(
                        "text-lg font-black tracking-tight"
                      )}
                    >
                      {
                        item.value
                      }
                    </div>

                    <div
                      className={cn(
                        "mt-2 text-[10px] font-semibold uppercase tracking-[0.2em] text-muted-foreground"
                      )}
                    >
                      {
                        item.label
                      }
                    </div>
                  </div>
                );
              }
            )}
          </div>
        </div>
      </section>

      {saveMessage ? (
        <section
          className={cn(
            "rounded-3xl border border-emerald-500/20 bg-emerald-500/10 p-5"
          )}
        >
          <div
            className={cn(
              "flex items-start gap-4"
            )}
          >
            <div
              className={cn(
                "flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl border border-emerald-500/20 bg-emerald-500/10"
              )}
            >
              <CheckCircle2
                className={cn(
                  "h-5 w-5 text-emerald-400"
                )}
              />
            </div>

            <div
              className={cn(
                "space-y-1"
              )}
            >
              <div
                className={cn(
                  "font-semibold text-emerald-400"
                )}
              >
                Configuration synchronized
              </div>

              <div
                className={cn(
                  "text-sm leading-7 text-emerald-100/90"
                )}
              >
                {saveMessage}
              </div>
            </div>
          </div>
        </section>
      ) : null}

      <section
        className={cn(
          "grid grid-cols-1 gap-8 xl:grid-cols-[1.1fr_0.9fr]"
        )}
      >
        <div
          className={cn(
            "flex flex-col gap-8"
          )}
        >
          <div
            className={cn(
              "rounded-[36px] border border-border bg-card/60 p-8 backdrop-blur-sm"
            )}
          >
            <div
              className={cn(
                "flex items-center gap-4"
              )}
            >
              <div
                className={cn(
                  "flex h-14 w-14 items-center justify-center rounded-2xl border border-primary/20 bg-primary/10"
                )}
              >
                <Workflow
                  className={cn(
                    "h-7 w-7 text-primary"
                  )}
                />
              </div>

              <div>
                <div
                  className={cn(
                    "text-sm font-semibold uppercase tracking-[0.2em] text-primary"
                  )}
                >
                  Runtime Governance
                </div>

                <h2
                  className={cn(
                    "mt-1 text-2xl font-black tracking-tight"
                  )}
                >
                  Deterministic execution controls
                </h2>
              </div>
            </div>

            <div
              className={cn(
                "mt-8 space-y-5"
              )}
            >
              {[
                {
                  key:
                    "deterministicExecution",

                  label:
                    "Deterministic execution",

                  description:
                    "Enforce reproducible sequential workflow execution across all orchestration stages.",

                  icon:
                    Sparkles
                },

                {
                  key:
                    "governanceValidation",

                  label:
                    "Governance validation",

                  description:
                    "Require policy enforcement and execution validation before operational runtime actions.",

                  icon:
                    ShieldCheck
                },

                {
                  key:
                    "escalationWorkflows",

                  label:
                    "Escalation workflows",

                  description:
                    "Trigger structured escalation handling for governance violations and operational risk detection.",

                  icon:
                    AlertTriangle
                },

                {
                  key:
                    "rollbackProtection",

                  label:
                    "Rollback protection",

                  description:
                    "Preserve rollback-safe deployment checkpoints and immutable recovery snapshots.",

                  icon:
                    RefreshCcw
                },

                {
                  key:
                    "observabilityTracing",

                  label:
                    "Observability tracing",

                  description:
                    "Enable structured execution telemetry, metrics synchronization, and operational event tracing.",

                  icon:
                    Eye
                },

                {
                  key:
                    "auditRetention",

                  label:
                    "Audit retention",

                  description:
                    "Persist audit evidence, governance decisions, and execution traceability artifacts.",

                  icon:
                    Database
                },

                {
                  key:
                    "deploymentApprovals",

                  label:
                    "Deployment approvals",

                  description:
                    "Require governance-approved release validation before deployment orchestration.",

                  icon:
                    CheckCircle2
                },

                {
                  key:
                    "policyAsCode",

                  label:
                    "Policy-as-code enforcement",

                  description:
                    "Synchronize execution rules through deterministic policy enforcement layers.",

                  icon:
                    LockKeyhole
                }
              ].map(
                (
                  item
                ) => {
                  const Icon =
                    item.icon;

                  const enabled =
                    runtimeSettings[
                      item.key as keyof RuntimeSettingsState
                    ];

                  return (
                    <div
                      key={
                        item.key
                      }
                      className={cn(
                        "flex flex-col gap-5 rounded-3xl border border-border bg-background/50 p-6 lg:flex-row lg:items-center lg:justify-between"
                      )}
                    >
                      <div
                        className={cn(
                          "flex items-start gap-5"
                        )}
                      >
                        <div
                          className={cn(
                            "flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl border border-primary/20 bg-primary/10"
                          )}
                        >
                          <Icon
                            className={cn(
                              "h-7 w-7 text-primary"
                            )}
                          />
                        </div>

                        <div
                          className={cn(
                            "space-y-2"
                          )}
                        >
                          <div
                            className={cn(
                              "flex flex-wrap items-center gap-3"
                            )}
                          >
                            <div
                              className={cn(
                                "text-lg font-semibold tracking-tight"
                              )}
                            >
                              {
                                item.label
                              }
                            </div>

                            <Badge
                              variant={
                                enabled
                                  ? "success"
                                  : "warning"
                              }
                            >
                              {enabled
                                ? "ENABLED"
                                : "DISABLED"}
                            </Badge>
                          </div>

                          <p
                            className={cn(
                              "max-w-2xl text-sm leading-8 text-muted-foreground"
                            )}
                          >
                            {
                              item.description
                            }
                          </p>
                        </div>
                      </div>

                      <button
                        type="button"
                        onClick={(): void => {
                          handleRuntimeToggle(
                            item.key as keyof RuntimeSettingsState
                          );
                        }}
                        className={cn(
                          "relative inline-flex h-8 w-16 shrink-0 items-center rounded-full border transition-all duration-300",
                          enabled
                            ? "border-emerald-500/20 bg-emerald-500/20"
                            : "border-border bg-background"
                        )}
                      >
                        <span
                          className={cn(
                            "absolute h-6 w-6 rounded-full transition-all duration-300",
                            enabled
                              ? "left-[34px] bg-emerald-400"
                              : "left-1 bg-muted"
                          )}
                        />
                      </button>
                    </div>
                  );
                }
              )}
            </div>
          </div>

          <div
            className={cn(
              "rounded-[36px] border border-border bg-card/60 p-8 backdrop-blur-sm"
            )}
          >
            <div
              className={cn(
                "flex items-center gap-4"
              )}
            >
              <div
                className={cn(
                  "flex h-14 w-14 items-center justify-center rounded-2xl border border-primary/20 bg-primary/10"
                )}
              >
                <Bell
                  className={cn(
                    "h-7 w-7 text-primary"
                  )}
                />
              </div>

              <div>
                <div
                  className={cn(
                    "text-sm font-semibold uppercase tracking-[0.2em] text-primary"
                  )}
                >
                  Notifications
                </div>

                <h2
                  className={cn(
                    "mt-1 text-2xl font-black tracking-tight"
                  )}
                >
                  Operational alert synchronization
                </h2>
              </div>
            </div>

            <div
              className={cn(
                "mt-8 grid grid-cols-1 gap-5"
              )}
            >
              {[
                {
                  key:
                    "workflowFailures",

                  label:
                    "Workflow failures"
                },

                {
                  key:
                    "escalationAlerts",

                  label:
                    "Escalation alerts"
                },

                {
                  key:
                    "deploymentEvents",

                  label:
                    "Deployment events"
                },

                {
                  key:
                    "auditReports",

                  label:
                    "Audit reports"
                },

                {
                  key:
                    "securityFindings",

                  label:
                    "Security findings"
                }
              ].map(
                (
                  item
                ) => {
                  const enabled =
                    notificationSettings[
                      item.key as keyof NotificationSettingsState
                    ];

                  return (
                    <div
                      key={
                        item.key
                      }
                      className={cn(
                        "flex items-center justify-between gap-4 rounded-2xl border border-border bg-background/50 px-5 py-5"
                      )}
                    >
                      <div
                        className={cn(
                          "space-y-1"
                        )}
                      >
                        <div
                          className={cn(
                            "font-semibold"
                          )}
                        >
                          {
                            item.label
                          }
                        </div>

                        <div
                          className={cn(
                            "text-sm text-muted-foreground"
                          )}
                        >
                          Governance-aware operational
                          notification delivery
                        </div>
                      </div>

                      <button
                        type="button"
                        onClick={(): void => {
                          handleNotificationToggle(
                            item.key as keyof NotificationSettingsState
                          );
                        }}
                        className={cn(
                          "relative inline-flex h-8 w-16 shrink-0 items-center rounded-full border transition-all duration-300",
                          enabled
                            ? "border-emerald-500/20 bg-emerald-500/20"
                            : "border-border bg-background"
                        )}
                      >
                        <span
                          className={cn(
                            "absolute h-6 w-6 rounded-full transition-all duration-300",
                            enabled
                              ? "left-[34px] bg-emerald-400"
                              : "left-1 bg-muted"
                          )}
                        />
                      </button>
                    </div>
                  );
                }
              )}
            </div>
          </div>
        </div>

        <div
          className={cn(
            "flex flex-col gap-8"
          )}
        >
          <div
            className={cn(
              "rounded-[36px] border border-border bg-card/60 p-8 backdrop-blur-sm"
            )}
          >
            <div
              className={cn(
                "flex items-center gap-4"
              )}
            >
              <div
                className={cn(
                  "flex h-14 w-14 items-center justify-center rounded-2xl border border-primary/20 bg-primary/10"
                )}
              >
                <Globe
                  className={cn(
                    "h-7 w-7 text-primary"
                  )}
                />
              </div>

              <div>
                <div
                  className={cn(
                    "text-sm font-semibold uppercase tracking-[0.2em] text-primary"
                  )}
                >
                  Platform Configuration
                </div>

                <h2
                  className={cn(
                    "mt-1 text-2xl font-black tracking-tight"
                  )}
                >
                  Enterprise runtime settings
                </h2>
              </div>
            </div>

            <div
              className={cn(
                "mt-8 space-y-6"
              )}
            >
              <div
                className={cn(
                  "space-y-2"
                )}
              >
                <label
                  className={cn(
                    "text-sm font-semibold"
                  )}
                >
                  Organization Name
                </label>

                <input
                  name="organizationName"
                  value={
                    platformSettings.organizationName
                  }
                  onChange={
                    handlePlatformChange
                  }
                  className={cn(
                    "flex h-14 w-full rounded-2xl border border-border bg-background/70 px-5 text-sm outline-none transition-all duration-200",
                    "focus:border-primary/40 focus:ring-2 focus:ring-primary/20"
                  )}
                />
              </div>

              <div
                className={cn(
                  "space-y-2"
                )}
              >
                <label
                  className={cn(
                    "text-sm font-semibold"
                  )}
                >
                  Default Environment
                </label>

                <select
                  name="defaultEnvironment"
                  value={
                    platformSettings.defaultEnvironment
                  }
                  onChange={
                    handlePlatformChange
                  }
                  className={cn(
                    "flex h-14 w-full rounded-2xl border border-border bg-background/70 px-5 text-sm outline-none transition-all duration-200",
                    "focus:border-primary/40 focus:ring-2 focus:ring-primary/20"
                  )}
                >
                  <option value="development">
                    Development
                  </option>

                  <option value="staging">
                    Staging
                  </option>

                  <option value="production">
                    Production
                  </option>
                </select>
              </div>

              <div
                className={cn(
                  "grid grid-cols-1 gap-6 sm:grid-cols-2"
                )}
              >
                <div
                  className={cn(
                    "space-y-2"
                  )}
                >
                  <label
                    className={cn(
                      "text-sm font-semibold"
                    )}
                  >
                    Audit Retention Days
                  </label>

                  <input
                    name="retentionDays"
                    type="number"
                    min={30}
                    value={
                      platformSettings.retentionDays
                    }
                    onChange={
                      handlePlatformChange
                    }
                    className={cn(
                      "flex h-14 w-full rounded-2xl border border-border bg-background/70 px-5 text-sm outline-none transition-all duration-200",
                      "focus:border-primary/40 focus:ring-2 focus:ring-primary/20"
                    )}
                  />
                </div>

                <div
                  className={cn(
                    "space-y-2"
                  )}
                >
                  <label
                    className={cn(
                      "text-sm font-semibold"
                    )}
                  >
                    Max Workflow Retries
                  </label>

                  <input
                    name="maxWorkflowRetries"
                    type="number"
                    min={1}
                    max={10}
                    value={
                      platformSettings.maxWorkflowRetries
                    }
                    onChange={
                      handlePlatformChange
                    }
                    className={cn(
                      "flex h-14 w-full rounded-2xl border border-border bg-background/70 px-5 text-sm outline-none transition-all duration-200",
                      "focus:border-primary/40 focus:ring-2 focus:ring-primary/20"
                    )}
                  />
                </div>
              </div>
            </div>

            <div
              className={cn(
                "mt-8 rounded-3xl border border-primary/20 bg-primary/5 p-6"
              )}
            >
              <div
                className={cn(
                  "flex items-start gap-4"
                )}
              >
                <div
                  className={cn(
                    "flex h-12 w-12 items-center justify-center rounded-2xl border border-primary/20 bg-primary/10"
                  )}
                >
                  <ShieldCheck
                    className={cn(
                      "h-6 w-6 text-primary"
                    )}
                  />
                </div>

                <div
                  className={cn(
                    "space-y-2"
                  )}
                >
                  <div
                    className={cn(
                      "font-semibold"
                    )}
                  >
                    Governance-safe configuration
                  </div>

                  <p
                    className={cn(
                      "text-sm leading-8 text-muted-foreground"
                    )}
                  >
                    Configuration updates are preserved
                    through audit-safe synchronization,
                    deterministic validation, rollback
                    checkpoints, and operational review
                    workflows before runtime activation.
                  </p>
                </div>
              </div>
            </div>
          </div>

          <div
            className={cn(
              "rounded-[36px] border border-border bg-card/60 p-8 backdrop-blur-sm"
            )}
          >
            <div
              className={cn(
                "space-y-5"
              )}
            >
              <div
                className={cn(
                  "flex items-center gap-4"
                )}
              >
                <div
                  className={cn(
                    "flex h-14 w-14 items-center justify-center rounded-2xl border border-primary/20 bg-primary/10"
                  )}
                >
                  <ShieldCheck
                    className={cn(
                      "h-7 w-7 text-primary"
                    )}
                  />
                </div>

                <div>
                  <div
                    className={cn(
                      "text-sm font-semibold uppercase tracking-[0.2em] text-primary"
                    )}
                  >
                    Governance Controls
                  </div>

                  <h2
                    className={cn(
                      "mt-1 text-2xl font-black tracking-tight"
                    )}
                  >
                    Operational safeguards
                  </h2>
                </div>
              </div>

              <div
                className={cn(
                  "space-y-4"
                )}
              >
                {GOVERNANCE_CONTROLS.map(
                  (
                    item
                  ) => {
                    return (
                      <div
                        key={
                          item
                        }
                        className={cn(
                          "flex items-start gap-4 rounded-2xl border border-border bg-background/50 p-5"
                        )}
                      >
                        <div
                          className={cn(
                            "mt-1 flex h-9 w-9 shrink-0 items-center justify-center rounded-2xl border border-emerald-500/20 bg-emerald-500/10"
                          )}
                        >
                          <CheckCircle2
                            className={cn(
                              "h-4 w-4 text-emerald-400"
                            )}
                          />
                        </div>

                        <div
                          className={cn(
                            "text-sm leading-8 text-muted-foreground"
                          )}
                        >
                          {item}
                        </div>
                      </div>
                    );
                  }
                )}
              </div>
            </div>
          </div>
        </div>
      </section>

      <section
        className={cn(
          "flex flex-col gap-6 rounded-[36px] border border-border bg-card/60 p-8 backdrop-blur-sm xl:flex-row xl:items-center xl:justify-between"
        )}
      >
        <div
          className={cn(
            "max-w-4xl space-y-3"
          )}
        >
          <div
            className={cn(
              "text-2xl font-black tracking-tight"
            )}
          >
            Persist governance-aware runtime configuration
          </div>

          <p
            className={cn(
              "text-sm leading-8 text-muted-foreground"
            )}
          >
            Synchronize deterministic orchestration
            settings, policy enforcement rules, audit
            retention controls, escalation workflows,
            and operational governance safeguards across
            enterprise runtime infrastructure.
          </p>
        </div>

        <Button
          size="lg"
          disabled={isSaving}
          onClick={handleSave}
          leftIcon={
            isSaving ? (
              <RefreshCcw className="h-5 w-5 animate-spin" />
            ) : (
              <Save className="h-5 w-5" />
            )
          }
        >
          {isSaving
            ? "Synchronizing Runtime"
            : "Save Configuration"}
        </Button>
      </section>
    </div>
  );
}