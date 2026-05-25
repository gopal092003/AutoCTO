"use client";

import * as React from "react";

import {
  Activity,
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  Clock3,
  Globe2,
  RotateCcw,
  ShieldAlert
} from "lucide-react";

import { cn } from "@/lib/utils";

import { Badge } from "@/components/common/Badge";

import { Button } from "@/components/common/Button";

import type {
  DeploymentExecutionStatus
} from "@/components/deploy/DeploymentStatus";

export interface DeploymentCardProperties {
  readonly id: string;

  readonly applicationName: string;

  readonly environment: string;

  readonly version: string;

  readonly status: DeploymentExecutionStatus;

  readonly initiatedBy: string;

  readonly startedAt: string;

  readonly completedAt?: string;

  readonly runtime?: string;

  readonly region?: string;

  readonly deterministic?: boolean;

  readonly rollbackReady?: boolean;

  readonly governanceValidated?: boolean;

  readonly escalationRequired?: boolean;

  readonly progress?: number;

  readonly className?: string;

  readonly onView?: () => void;

  readonly onRollback?: () => void;

  readonly onRetry?: () => void;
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

  readonly borderClassName: string;

  readonly glowClassName: string;
} {
  switch (status) {
    case "DEPLOYING":
    case "VERIFYING":
      return {
        badgeVariant: "running",

        icon: (
          <Activity className="h-5 w-5 animate-pulse" />
        ),

        borderClassName:
          "border-primary/30",

        glowClassName:
          "shadow-[0_0_40px_rgba(59,130,246,0.12)]"
      };

    case "COMPLETED":
      return {
        badgeVariant: "success",

        icon: (
          <CheckCircle2 className="h-5 w-5" />
        ),

        borderClassName:
          "border-audit-success/30",

        glowClassName:
          "shadow-[0_0_40px_rgba(34,197,94,0.10)]"
      };

    case "FAILED":
      return {
        badgeVariant: "danger",

        icon: (
          <AlertTriangle className="h-5 w-5" />
        ),

        borderClassName:
          "border-audit-danger/30",

        glowClassName:
          "shadow-[0_0_40px_rgba(239,68,68,0.10)]"
      };

    case "ROLLED_BACK":
      return {
        badgeVariant: "warning",

        icon: (
          <RotateCcw className="h-5 w-5" />
        ),

        borderClassName:
          "border-audit-warning/30",

        glowClassName:
          "shadow-[0_0_40px_rgba(245,158,11,0.10)]"
      };

    case "PAUSED":
      return {
        badgeVariant: "paused",

        icon: (
          <Clock3 className="h-5 w-5" />
        ),

        borderClassName:
          "border-workflow-paused/30",

        glowClassName:
          "shadow-[0_0_40px_rgba(251,191,36,0.10)]"
      };

    case "ESCALATED":
      return {
        badgeVariant: "danger",

        icon: (
          <ShieldAlert className="h-5 w-5" />
        ),

        borderClassName:
          "border-audit-danger/40",

        glowClassName:
          "shadow-[0_0_40px_rgba(220,38,38,0.14)]"
      };

    case "QUEUED":
    case "PENDING":
    default:
      return {
        badgeVariant: "secondary",

        icon: (
          <Clock3 className="h-5 w-5" />
        ),

        borderClassName:
          "border-border",

        glowClassName:
          ""
      };
  }
}

export function DeploymentCard({
  id,
  applicationName,
  environment,
  version,
  status,
  initiatedBy,
  startedAt,
  completedAt,
  runtime,
  region,
  deterministic = true,
  rollbackReady = true,
  governanceValidated = true,
  escalationRequired = false,
  progress = 0,
  className,
  onView,
  onRollback,
  onRetry
}: DeploymentCardProperties): React.ReactElement {
  const configuration =
    resolveStatusConfiguration(status);

  return (
    <div
      className={cn(
        "overflow-hidden rounded-2xl border bg-card/80",
        "backdrop-blur-sm transition-all duration-300",
        "hover:-translate-y-1 hover:border-primary/30",
        configuration.borderClassName,
        configuration.glowClassName,
        className
      )}
    >
      <div className="p-6">
        <div
          className={cn(
            "space-y-6"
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
                  "flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl",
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
                  <h3
                    className={cn(
                      "text-xl font-semibold tracking-tight"
                    )}
                  >
                    {applicationName}
                  </h3>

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

                <div
                  className={cn(
                    "flex flex-wrap items-center gap-2"
                  )}
                >
                  {deterministic ? (
                    <Badge variant="success">
                      Deterministic
                    </Badge>
                  ) : null}

                  {governanceValidated ? (
                    <Badge variant="outline">
                      Governance Validated
                    </Badge>
                  ) : (
                    <Badge variant="warning">
                      Governance Pending
                    </Badge>
                  )}

                  {rollbackReady ? (
                    <Badge variant="secondary">
                      Rollback Ready
                    </Badge>
                  ) : (
                    <Badge variant="danger">
                      Rollback Disabled
                    </Badge>
                  )}

                  {escalationRequired ? (
                    <Badge variant="danger">
                      Escalated
                    </Badge>
                  ) : null}
                </div>

                <p
                  className={cn(
                    "max-w-3xl text-sm leading-7 text-muted-foreground"
                  )}
                >
                  Structured deployment execution
                  with audit traceability,
                  rollback enforcement,
                  governance-aware orchestration,
                  and operational resilience
                  validation.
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
                  {id}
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
                    "text-xs uppercase tracking-wide text-muted-foreground"
                  )}
                >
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
              "grid grid-cols-1 gap-4",
              "lg:grid-cols-4"
            )}
          >
            <div
              className={cn(
                "rounded-xl border border-border",
                "bg-background/40 p-4"
              )}
            >
              <div
                className={cn(
                  "text-xs uppercase tracking-wide text-muted-foreground"
                )}
              >
                Initiated By
              </div>

              <div
                className={cn(
                  "mt-2 text-sm font-medium"
                )}
              >
                {initiatedBy}
              </div>
            </div>

            <div
              className={cn(
                "rounded-xl border border-border",
                "bg-background/40 p-4"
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
                {startedAt}
              </div>
            </div>

            <div
              className={cn(
                "rounded-xl border border-border",
                "bg-background/40 p-4"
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
                {completedAt ??
                  "In Progress"}
              </div>
            </div>

            <div
              className={cn(
                "rounded-xl border border-border",
                "bg-background/40 p-4"
              )}
            >
              <div
                className={cn(
                  "flex items-center gap-2 text-xs uppercase tracking-wide text-muted-foreground"
                )}
              >
                <Globe2 className="h-3.5 w-3.5" />

                Region
              </div>

              <div
                className={cn(
                  "mt-2 text-sm font-medium"
                )}
              >
                {region ??
                  "Global"}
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
                  status ===
                    "COMPLETED" &&
                    "bg-audit-success",
                  status ===
                    "FAILED" &&
                    "bg-audit-danger",
                  status ===
                    "ROLLED_BACK" &&
                    "bg-audit-warning",
                  status !==
                    "COMPLETED" &&
                    status !==
                      "FAILED" &&
                    status !==
                      "ROLLED_BACK" &&
                    "bg-primary"
                )}
                style={{
                  width: `${progress}%`
                }}
              />
            </div>
          </div>

          {escalationRequired ? (
            <div
              className={cn(
                "flex items-start gap-4 rounded-2xl",
                "border border-audit-danger/30",
                "bg-audit-danger/10 p-5"
              )}
            >
              <ShieldAlert
                className={cn(
                  "mt-0.5 h-6 w-6 shrink-0 text-audit-danger"
                )}
              />

              <div
                className={cn(
                  "space-y-2"
                )}
              >
                <h4
                  className={cn(
                    "font-semibold text-audit-danger"
                  )}
                >
                  Operational Escalation Active
                </h4>

                <p
                  className={cn(
                    "text-sm leading-7 text-muted-foreground"
                  )}
                >
                  Deployment execution requires
                  governance review, operational
                  approval, or compliance
                  validation before continuation.
                </p>
              </div>
            </div>
          ) : null}

          <div
            className={cn(
              "flex flex-wrap items-center justify-between gap-4 border-t border-border pt-5"
            )}
          >
            <div
              className={cn(
                "flex flex-wrap items-center gap-2"
              )}
            >
              <Badge variant="success">
                Audit Logging Active
              </Badge>

              <Badge variant="outline">
                Replay Compatible
              </Badge>

              <Badge variant="terminal">
                Immutable Traceability
              </Badge>
            </div>

            <div
              className={cn(
                "flex flex-wrap items-center gap-3"
              )}
            >
              {status === "FAILED" &&
              onRetry ? (
                <Button
                  variant="warning"
                  size="sm"
                  onClick={onRetry}
                  leftIcon={
                    <RotateCcw className="h-4 w-4" />
                  }
                >
                  Retry
                </Button>
              ) : null}

              {rollbackReady &&
              onRollback ? (
                <Button
                  variant="outline"
                  size="sm"
                  onClick={onRollback}
                  leftIcon={
                    <RotateCcw className="h-4 w-4" />
                  }
                >
                  Rollback
                </Button>
              ) : null}

              {onView ? (
                <Button
                  size="sm"
                  onClick={onView}
                  rightIcon={
                    <ArrowRight className="h-4 w-4" />
                  }
                >
                  View Deployment
                </Button>
              ) : null}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default DeploymentCard;