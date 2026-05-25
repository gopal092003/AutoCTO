"use client";

import * as React from "react";

import {
  AlertTriangle,
  CheckCircle2,
  ChevronDown,
  Cloud,
  Globe2,
  Lock,
  Server,
  ShieldAlert
} from "lucide-react";

import { cn } from "@/lib/utils";

import { Badge } from "@/components/common/Badge";

export type DeploymentEnvironmentType =
  | "LOCAL"
  | "DEVELOPMENT"
  | "STAGING"
  | "PRODUCTION"
  | "DISASTER_RECOVERY";

export interface DeploymentEnvironment {
  readonly id: string;

  readonly name: string;

  readonly type: DeploymentEnvironmentType;

  readonly region?: string;

  readonly cluster?: string;

  readonly protected?: boolean;

  readonly governanceRequired?: boolean;

  readonly rollbackReady?: boolean;

  readonly healthStatus?:
    | "HEALTHY"
    | "DEGRADED"
    | "OFFLINE";

  readonly deploymentStatus?:
    | "IDLE"
    | "DEPLOYING"
    | "FAILED"
    | "READY";

  readonly description?: string;
}

export interface EnvironmentSelectorProperties {
  readonly environments: DeploymentEnvironment[];

  readonly selectedEnvironmentId?: string;

  readonly disabled?: boolean;

  readonly className?: string;

  readonly onChange: (
    environment: DeploymentEnvironment
  ) => void;
}

function resolveEnvironmentIcon(
  type: DeploymentEnvironmentType
): React.ReactNode {
  switch (type) {
    case "LOCAL":
      return (
        <Server className="h-5 w-5" />
      );

    case "DEVELOPMENT":
      return (
        <Cloud className="h-5 w-5" />
      );

    case "STAGING":
      return (
        <Globe2 className="h-5 w-5" />
      );

    case "PRODUCTION":
      return (
        <ShieldAlert className="h-5 w-5" />
      );

    case "DISASTER_RECOVERY":
      return (
        <Lock className="h-5 w-5" />
      );

    default:
      return (
        <Cloud className="h-5 w-5" />
      );
  }
}

function resolveHealthVariant(
  healthStatus?: DeploymentEnvironment["healthStatus"]
):
  | "success"
  | "warning"
  | "danger"
  | "secondary" {
  switch (healthStatus) {
    case "HEALTHY":
      return "success";

    case "DEGRADED":
      return "warning";

    case "OFFLINE":
      return "danger";

    default:
      return "secondary";
  }
}

function resolveDeploymentVariant(
  deploymentStatus?: DeploymentEnvironment["deploymentStatus"]
):
  | "success"
  | "warning"
  | "danger"
  | "secondary"
  | "running" {
  switch (deploymentStatus) {
    case "READY":
      return "success";

    case "DEPLOYING":
      return "running";

    case "FAILED":
      return "danger";

    case "IDLE":
    default:
      return "secondary";
  }
}

export function EnvironmentSelector({
  environments,
  selectedEnvironmentId,
  disabled = false,
  className,
  onChange
}: EnvironmentSelectorProperties): React.ReactElement {
  const [open, setOpen] =
    React.useState<boolean>(false);

  const selectedEnvironment =
    React.useMemo(() => {
      return environments.find(
        (environment) =>
          environment.id ===
          selectedEnvironmentId
      );
    }, [
      environments,
      selectedEnvironmentId
    ]);

  return (
    <div
      className={cn(
        "relative w-full",
        className
      )}
    >
      <div
        className={cn(
          "space-y-4 rounded-2xl border border-border",
          "bg-card/80 p-5 backdrop-blur-sm"
        )}
      >
        <div
          className={cn(
            "space-y-2"
          )}
        >
          <div
            className={cn(
              "flex flex-wrap items-center gap-2"
            )}
          >
            <h3
              className={cn(
                "text-lg font-semibold tracking-tight"
              )}
            >
              Deployment Environment
            </h3>

            <Badge variant="terminal">
              Deterministic Deployment
            </Badge>

            <Badge variant="success">
              Governance Protected
            </Badge>
          </div>

          <p
            className={cn(
              "text-sm leading-7 text-muted-foreground"
            )}
          >
            Select a deployment target with
            rollback validation, audit
            traceability, and governance-aware
            operational controls.
          </p>
        </div>

        <button
          type="button"
          disabled={disabled}
          onClick={() => {
            setOpen((previous) => {
              return !previous;
            });
          }}
          className={cn(
            "flex w-full items-center justify-between rounded-2xl border",
            "border-border bg-background/50 px-5 py-4",
            "transition-all duration-200",
            "hover:border-primary/30",
            "focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20",
            "disabled:cursor-not-allowed disabled:opacity-60"
          )}
        >
          <div
            className={cn(
              "flex min-w-0 items-center gap-4"
            )}
          >
            <div
              className={cn(
                "flex h-12 w-12 shrink-0 items-center justify-center",
                "rounded-xl border border-primary/20",
                "bg-primary/10 text-primary"
              )}
            >
              {resolveEnvironmentIcon(
                selectedEnvironment?.type ??
                  "DEVELOPMENT"
              )}
            </div>

            <div
              className={cn(
                "min-w-0 text-left"
              )}
            >
              <div
                className={cn(
                  "truncate text-sm font-semibold"
                )}
              >
                {selectedEnvironment?.name ??
                  "Select Environment"}
              </div>

              <div
                className={cn(
                  "mt-1 flex flex-wrap items-center gap-2"
                )}
              >
                {selectedEnvironment ? (
                  <>
                    <Badge variant="outline">
                      {
                        selectedEnvironment.type
                      }
                    </Badge>

                    {selectedEnvironment.region ? (
                      <Badge variant="secondary">
                        {
                          selectedEnvironment.region
                        }
                      </Badge>
                    ) : null}

                    {selectedEnvironment.protected ? (
                      <Badge variant="warning">
                        Protected
                      </Badge>
                    ) : null}
                  </>
                ) : (
                  <span
                    className={cn(
                      "text-xs text-muted-foreground"
                    )}
                  >
                    No deployment target selected
                  </span>
                )}
              </div>
            </div>
          </div>

          <ChevronDown
            className={cn(
              "h-5 w-5 shrink-0 text-muted-foreground transition-transform duration-200",
              open &&
                "rotate-180"
            )}
          />
        </button>

        {selectedEnvironment
          ?.governanceRequired ? (
          <div
            className={cn(
              "flex items-start gap-3 rounded-xl",
              "border border-audit-warning/30",
              "bg-audit-warning/10 p-4"
            )}
          >
            <AlertTriangle
              className={cn(
                "mt-0.5 h-5 w-5 shrink-0 text-audit-warning"
              )}
            />

            <div
              className={cn(
                "space-y-1"
              )}
            >
              <div
                className={cn(
                  "text-sm font-semibold"
                )}
              >
                Governance Approval Required
              </div>

              <div
                className={cn(
                  "text-sm leading-7 text-muted-foreground"
                )}
              >
                This deployment target requires
                explicit operational review,
                compliance validation, and
                approval workflows before
                production execution.
              </div>
            </div>
          </div>
        ) : null}
      </div>

      {open ? (
        <div
          className={cn(
            "absolute left-0 right-0 top-[calc(100%+12px)] z-50",
            "overflow-hidden rounded-2xl border border-border",
            "bg-card shadow-2xl backdrop-blur-md"
          )}
        >
          <div
            className={cn(
              "max-h-[520px] overflow-y-auto p-3"
            )}
          >
            <div
              className={cn(
                "space-y-3"
              )}
            >
              {environments.map(
                (environment) => {
                  const selected =
                    environment.id ===
                    selectedEnvironmentId;

                  return (
                    <button
                      key={
                        environment.id
                      }
                      type="button"
                      onClick={() => {
                        onChange(
                          environment
                        );

                        setOpen(
                          false
                        );
                      }}
                      className={cn(
                        "w-full rounded-2xl border p-5 text-left transition-all duration-200",
                        selected
                          ? "border-primary bg-primary/5"
                          : "border-border bg-background/40 hover:border-primary/30"
                      )}
                    >
                      <div
                        className={cn(
                          "space-y-4"
                        )}
                      >
                        <div
                          className={cn(
                            "flex flex-col gap-4",
                            "xl:flex-row xl:items-start xl:justify-between"
                          )}
                        >
                          <div
                            className={cn(
                              "flex items-start gap-4"
                            )}
                          >
                            <div
                              className={cn(
                                "flex h-12 w-12 shrink-0 items-center justify-center",
                                "rounded-xl border border-primary/20",
                                "bg-primary/10 text-primary"
                              )}
                            >
                              {resolveEnvironmentIcon(
                                environment.type
                              )}
                            </div>

                            <div
                              className={cn(
                                "space-y-2"
                              )}
                            >
                              <div
                                className={cn(
                                  "flex flex-wrap items-center gap-2"
                                )}
                              >
                                <div
                                  className={cn(
                                    "text-sm font-semibold"
                                  )}
                                >
                                  {
                                    environment.name
                                  }
                                </div>

                                {selected ? (
                                  <Badge variant="success">
                                    Selected
                                  </Badge>
                                ) : null}
                              </div>

                              <div
                                className={cn(
                                  "flex flex-wrap items-center gap-2"
                                )}
                              >
                                <Badge variant="outline">
                                  {
                                    environment.type
                                  }
                                </Badge>

                                {environment.region ? (
                                  <Badge variant="secondary">
                                    {
                                      environment.region
                                    }
                                  </Badge>
                                ) : null}

                                {environment.cluster ? (
                                  <Badge variant="terminal">
                                    {
                                      environment.cluster
                                    }
                                  </Badge>
                                ) : null}
                              </div>

                              {environment.description ? (
                                <p
                                  className={cn(
                                    "max-w-3xl text-sm leading-7 text-muted-foreground"
                                  )}
                                >
                                  {
                                    environment.description
                                  }
                                </p>
                              ) : null}
                            </div>
                          </div>

                          <div
                            className={cn(
                              "flex flex-wrap items-center gap-2"
                            )}
                          >
                            <Badge
                              variant={resolveHealthVariant(
                                environment.healthStatus
                              )}
                            >
                              {environment.healthStatus ??
                                "UNKNOWN"}
                            </Badge>

                            <Badge
                              variant={resolveDeploymentVariant(
                                environment.deploymentStatus
                              )}
                            >
                              {environment.deploymentStatus ??
                                "IDLE"}
                            </Badge>
                          </div>
                        </div>

                        <div
                          className={cn(
                            "flex flex-wrap items-center gap-2"
                          )}
                        >
                          {environment.rollbackReady ? (
                            <Badge variant="success">
                              Rollback Ready
                            </Badge>
                          ) : (
                            <Badge variant="danger">
                              No Rollback
                            </Badge>
                          )}

                          {environment.governanceRequired ? (
                            <Badge variant="warning">
                              Governance Approval
                            </Badge>
                          ) : null}

                          {environment.protected ? (
                            <Badge variant="danger">
                              Protected Environment
                            </Badge>
                          ) : null}

                          {environment.healthStatus ===
                          "HEALTHY" ? (
                            <Badge variant="success">
                              <CheckCircle2 className="mr-1 h-3 w-3" />

                              Operational
                            </Badge>
                          ) : null}
                        </div>
                      </div>
                    </button>
                  );
                }
              )}
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
}

export default EnvironmentSelector;