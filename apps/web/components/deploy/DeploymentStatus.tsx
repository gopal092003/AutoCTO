"use client";

import * as React from "react";

import {
  Activity,
  AlertTriangle,
  CheckCircle2,
  Clock3,
  PauseCircle,
  RotateCcw,
  ShieldAlert,
  Timer,
  XCircle
} from "lucide-react";

import { cn } from "@/lib/utils";

import { Badge } from "@/components/common/Badge";

export type DeploymentExecutionStatus =
  | "PENDING"
  | "QUEUED"
  | "DEPLOYING"
  | "VERIFYING"
  | "COMPLETED"
  | "FAILED"
  | "ROLLED_BACK"
  | "PAUSED"
  | "ESCALATED";

export interface DeploymentStage {
  readonly id: string;

  readonly name: string;

  readonly status: DeploymentExecutionStatus;

  readonly duration?: string;

  readonly startedAt?: string;

  readonly completedAt?: string;

  readonly owner?: string;

  readonly details?: string;
}

export interface DeploymentStatusProperties {
  readonly deploymentId: string;

  readonly applicationName: string;

  readonly environment: string;

  readonly version: string;

  readonly status: DeploymentExecutionStatus;

  readonly progress?: number;

  readonly runtime?: string;

  readonly deterministic?: boolean;

  readonly rollbackReady?: boolean;

  readonly governanceValidated?: boolean;

  readonly escalationRequired?: boolean;

  readonly stages?: DeploymentStage[];

  readonly className?: string;
}

function resolveStatusConfiguration(
  status: DeploymentExecutionStatus
): {
  readonly badgeVariant:
    | "secondary"
    | "warning"
    | "danger"
    | "success"
    | "running"
    | "paused";

  readonly icon: React.ReactNode;

  readonly progressClassName: string;

  readonly cardClassName: string;
} {
  switch (status) {
    case "DEPLOYING":
    case "VERIFYING":
      return {
        badgeVariant: "running",

        icon: (
          <Activity className="h-5 w-5 animate-pulse" />
        ),

        progressClassName:
          "bg-primary",

        cardClassName:
          "border-primary/30"
      };

    case "COMPLETED":
      return {
        badgeVariant: "success",

        icon: (
          <CheckCircle2 className="h-5 w-5" />
        ),

        progressClassName:
          "bg-audit-success",

        cardClassName:
          "border-audit-success/30"
      };

    case "FAILED":
      return {
        badgeVariant: "danger",

        icon: (
          <XCircle className="h-5 w-5" />
        ),

        progressClassName:
          "bg-audit-danger",

        cardClassName:
          "border-audit-danger/30"
      };

    case "ROLLED_BACK":
      return {
        badgeVariant: "warning",

        icon: (
          <RotateCcw className="h-5 w-5" />
        ),

        progressClassName:
          "bg-audit-warning",

        cardClassName:
          "border-audit-warning/30"
      };

    case "PAUSED":
      return {
        badgeVariant: "paused",

        icon: (
          <PauseCircle className="h-5 w-5" />
        ),

        progressClassName:
          "bg-workflow-paused",

        cardClassName:
          "border-workflow-paused/30"
      };

    case "ESCALATED":
      return {
        badgeVariant: "danger",

        icon: (
          <ShieldAlert className="h-5 w-5" />
        ),

        progressClassName:
          "bg-audit-danger",

        cardClassName:
          "border-audit-danger/30"
      };

    case "QUEUED":
    case "PENDING":
    default:
      return {
        badgeVariant: "secondary",

        icon: (
          <Clock3 className="h-5 w-5" />
        ),

        progressClassName:
          "bg-muted-foreground",

        cardClassName:
          "border-border"
      };
  }
}

export function DeploymentStatus({
  deploymentId,
  applicationName,
  environment,
  version,
  status,
  progress = 0,
  runtime,
  deterministic = true,
  rollbackReady = true,
  governanceValidated = true,
  escalationRequired = false,
  stages = [],
  className
}: DeploymentStatusProperties): React.ReactElement {
  const configuration =
    resolveStatusConfiguration(status);

  return (
    <div
      className={cn(
        "overflow-hidden rounded-2xl border bg-card/80",
        "backdrop-blur-sm",
        configuration.cardClassName,
        className
      )}
    >
      <div
        className={cn(
          "border-b border-border px-6 py-5"
        )}
      >
        <div
          className={cn(
            "flex flex-col gap-6"
          )}
        >
          <div
            className={cn(
              "flex flex-col gap-5",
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
                  "flex h-14 w-14 items-center justify-center rounded-2xl",
                  "border border-primary/20 bg-primary/10 text-primary"
                )}
              >
                {configuration.icon}
              </div>

              <div
                className={cn(
                  "space-y-3"
                )}
              >
                <div
                  className={cn(
                    "flex flex-wrap items-center gap-2"
                  )}
                >
                  <h2
                    className={cn(
                      "text-2xl font-semibold tracking-tight"
                    )}
                  >
                    {applicationName}
                  </h2>

                  <Badge
                    variant={
                      configuration.badgeVariant
                    }
                  >
                    {status}
                  </Badge>

                  <Badge variant="outline">
                    {environment}
                  </Badge>

                  <Badge variant="terminal">
                    {version}
                  </Badge>
                </div>

                <p
                  className={cn(
                    "max-w-4xl text-sm leading-7 text-muted-foreground"
                  )}
                >
                  Deterministic deployment
                  orchestration with governance
                  enforcement, rollback
                  validation, audit preservation,
                  and operational safety controls.
                </p>
              </div>
            </div>

            <div
              className={cn(
                "grid grid-cols-1 gap-3 sm:grid-cols-2"
              )}
            >
              <div
                className={cn(
                  "rounded-xl border border-border",
                  "bg-background/50 px-4 py-3"
                )}
              >
                <div
                  className={cn(
                    "text-xs uppercase tracking-wide text-muted-foreground"
                  )}
                >
                  Deployment ID
                </div>

                <div
                  className={cn(
                    "mt-2 truncate font-mono text-sm"
                  )}
                >
                  {deploymentId}
                </div>
              </div>

              <div
                className={cn(
                  "rounded-xl border border-border",
                  "bg-background/50 px-4 py-3"
                )}
              >
                <div
                  className={cn(
                    "flex items-center gap-2 text-xs uppercase tracking-wide text-muted-foreground"
                  )}
                >
                  <Timer className="h-3.5 w-3.5" />

                  Runtime
                </div>

                <div
                  className={cn(
                    "mt-2 text-sm font-medium"
                  )}
                >
                  {runtime ??
                    "Pending"}
                </div>
              </div>
            </div>
          </div>

          <div
            className={cn(
              "space-y-3"
            )}
          >
            <div
              className={cn(
                "flex items-center justify-between"
              )}
            >
              <span
                className={cn(
                  "text-sm font-medium"
                )}
              >
                Deployment Progress
              </span>

              <span
                className={cn(
                  "text-sm font-semibold"
                )}
              >
                {progress}%
              </span>
            </div>

            <div
              className={cn(
                "h-3 overflow-hidden rounded-full bg-muted"
              )}
            >
              <div
                className={cn(
                  "h-full transition-all duration-500",
                  configuration.progressClassName
                )}
                style={{
                  width: `${progress}%`
                }}
              />
            </div>
          </div>

          <div
            className={cn(
              "flex flex-wrap items-center gap-2"
            )}
          >
            {deterministic ? (
              <Badge variant="success">
                Deterministic Runtime
              </Badge>
            ) : null}

            {rollbackReady ? (
              <Badge variant="outline">
                Rollback Ready
              </Badge>
            ) : (
              <Badge variant="danger">
                Rollback Disabled
              </Badge>
            )}

            {governanceValidated ? (
              <Badge variant="terminal">
                Governance Validated
              </Badge>
            ) : (
              <Badge variant="warning">
                Governance Pending
              </Badge>
            )}

            {escalationRequired ? (
              <Badge variant="danger">
                Escalation Required
              </Badge>
            ) : null}
          </div>

          {escalationRequired ? (
            <div
              className={cn(
                "flex items-start gap-4 rounded-2xl",
                "border border-audit-danger/30",
                "bg-audit-danger/10 p-5"
              )}
            >
              <AlertTriangle
                className={cn(
                  "mt-0.5 h-6 w-6 shrink-0 text-audit-danger"
                )}
              />

              <div
                className={cn(
                  "space-y-2"
                )}
              >
                <h3
                  className={cn(
                    "font-semibold text-audit-danger"
                  )}
                >
                  Deployment Escalation Active
                </h3>

                <p
                  className={cn(
                    "text-sm leading-7 text-muted-foreground"
                  )}
                >
                  Operational review, security
                  validation, or governance
                  approval is required before
                  deployment continuation or
                  production release.
                </p>
              </div>
            </div>
          ) : null}
        </div>
      </div>

      <div
        className={cn(
          "space-y-5 p-6"
        )}
      >
        <div
          className={cn(
            "flex flex-wrap items-center justify-between gap-3"
          )}
        >
          <div>
            <h3
              className={cn(
                "text-lg font-semibold tracking-tight"
              )}
            >
              Deployment Stages
            </h3>

            <p
              className={cn(
                "mt-1 text-sm text-muted-foreground"
              )}
            >
              Structured execution stages with
              audit traceability and rollback
              checkpoints.
            </p>
          </div>

          <Badge variant="secondary">
            {stages.length} stages
          </Badge>
        </div>

        {stages.length === 0 ? (
          <div
            className={cn(
              "flex flex-col items-center justify-center gap-4 rounded-2xl",
              "border border-dashed border-border px-6 py-16 text-center"
            )}
          >
            <Clock3
              className={cn(
                "h-10 w-10 text-muted-foreground"
              )}
            />

            <div
              className={cn(
                "space-y-2"
              )}
            >
              <h4
                className={cn(
                  "text-lg font-medium"
                )}
              >
                No deployment stages available
              </h4>

              <p
                className={cn(
                  "max-w-xl text-sm leading-7 text-muted-foreground"
                )}
              >
                Deployment execution stages will
                appear here once orchestration
                runtime execution begins.
              </p>
            </div>
          </div>
        ) : (
          <div
            className={cn(
              "space-y-4"
            )}
          >
            {stages.map((stage) => {
              const stageConfiguration =
                resolveStatusConfiguration(
                  stage.status
                );

              return (
                <div
                  key={stage.id}
                  className={cn(
                    "rounded-2xl border border-border",
                    "bg-background/40 p-5 transition-all duration-200",
                    "hover:border-primary/20"
                  )}
                >
                  <div
                    className={cn(
                      "flex flex-col gap-5",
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
                          "flex h-12 w-12 shrink-0 items-center justify-center rounded-xl",
                          "border border-border bg-card",
                          stageConfiguration.cardClassName
                        )}
                      >
                        {
                          stageConfiguration.icon
                        }
                      </div>

                      <div
                        className={cn(
                          "space-y-3"
                        )}
                      >
                        <div
                          className={cn(
                            "flex flex-wrap items-center gap-2"
                          )}
                        >
                          <h4
                            className={cn(
                              "text-sm font-semibold"
                            )}
                          >
                            {stage.name}
                          </h4>

                          <Badge
                            variant={
                              stageConfiguration.badgeVariant
                            }
                          >
                            {
                              stage.status
                            }
                          </Badge>
                        </div>

                        {stage.details ? (
                          <p
                            className={cn(
                              "max-w-3xl text-sm leading-7 text-muted-foreground"
                            )}
                          >
                            {
                              stage.details
                            }
                          </p>
                        ) : null}

                        <div
                          className={cn(
                            "flex flex-wrap items-center gap-2"
                          )}
                        >
                          {stage.owner ? (
                            <Badge variant="outline">
                              {
                                stage.owner
                              }
                            </Badge>
                          ) : null}

                          {stage.duration ? (
                            <Badge variant="secondary">
                              {
                                stage.duration
                              }
                            </Badge>
                          ) : null}
                        </div>
                      </div>
                    </div>

                    <div
                      className={cn(
                        "grid grid-cols-1 gap-3 sm:grid-cols-2"
                      )}
                    >
                      {stage.startedAt ? (
                        <div
                          className={cn(
                            "rounded-xl border border-border",
                            "bg-background/50 px-4 py-3"
                          )}
                        >
                          <div
                            className={cn(
                              "text-xs uppercase tracking-wide text-muted-foreground"
                            )}
                          >
                            Started
                          </div>

                          <div
                            className={cn(
                              "mt-2 text-sm font-medium"
                            )}
                          >
                            {
                              stage.startedAt
                            }
                          </div>
                        </div>
                      ) : null}

                      {stage.completedAt ? (
                        <div
                          className={cn(
                            "rounded-xl border border-border",
                            "bg-background/50 px-4 py-3"
                          )}
                        >
                          <div
                            className={cn(
                              "text-xs uppercase tracking-wide text-muted-foreground"
                            )}
                          >
                            Completed
                          </div>

                          <div
                            className={cn(
                              "mt-2 text-sm font-medium"
                            )}
                          >
                            {
                              stage.completedAt
                            }
                          </div>
                        </div>
                      ) : null}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      <div
        className={cn(
          "border-t border-border bg-background/20 px-6 py-4"
        )}
      >
        <div
          className={cn(
            "flex flex-col gap-3",
            "lg:flex-row lg:items-center lg:justify-between"
          )}
        >
          <div
            className={cn(
              "flex flex-wrap items-center gap-2"
            )}
          >
            <Badge variant="success">
              Immutable Deployment Logging
            </Badge>

            <Badge variant="outline">
              Deployment Replay Compatible
            </Badge>

            <Badge variant="terminal">
              Audit Traceability
            </Badge>
          </div>

          <div
            className={cn(
              "text-xs text-muted-foreground"
            )}
          >
            Deployment telemetry preserved for
            governance review, rollback
            validation, and operational audit
            evidence generation.
          </div>
        </div>
      </div>
    </div>
  );
}

export default DeploymentStatus;