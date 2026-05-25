"use client";

import * as React from "react";

import {
  AlertTriangle,
  CheckCircle2,
  Clock3,
  PauseCircle,
  PlayCircle,
  ShieldAlert,
  Workflow
} from "lucide-react";

import { Handle, Position } from "react-flow-renderer";

import { cn } from "@/lib/utils";

import { Badge } from "@/components/common/Badge";

import {
  AgentStatusBadge,
  type AgentExecutionStatus
} from "@/components/agents/AgentStatusBadge";

export interface WorkflowNodeData {
  readonly id: string;

  readonly label: string;

  readonly description?: string;

  readonly agent: string;

  readonly stage?: string;

  readonly status: AgentExecutionStatus;

  readonly executionTime?: string;

  readonly retryCount?: number;

  readonly governance?: string[];

  readonly escalationRequired?: boolean;
}

export interface WorkflowNodeProperties {
  readonly data: WorkflowNodeData;

  readonly selected?: boolean;

  readonly className?: string;
}

function resolveStatusIcon(
  status: AgentExecutionStatus
): React.ReactNode {
  switch (status) {
    case "RUNNING":
      return (
        <PlayCircle
          className={cn(
            "h-5 w-5 text-workflow-running"
          )}
        />
      );

    case "COMPLETED":
      return (
        <CheckCircle2
          className={cn(
            "h-5 w-5 text-audit-success"
          )}
        />
      );

    case "FAILED":
      return (
        <AlertTriangle
          className={cn(
            "h-5 w-5 text-audit-danger"
          )}
        />
      );

    case "ESCALATED":
      return (
        <ShieldAlert
          className={cn(
            "h-5 w-5 text-audit-danger"
          )}
        />
      );

    case "PAUSED":
      return (
        <PauseCircle
          className={cn(
            "h-5 w-5 text-workflow-paused"
          )}
        />
      );

    case "PENDING":
      return (
        <Clock3
          className={cn(
            "h-5 w-5 text-audit-warning"
          )}
        />
      );

    default:
      return (
        <Workflow
          className={cn(
            "h-5 w-5 text-primary"
          )}
        />
      );
  }
}

export function WorkflowNode({
  data,
  selected = false,
  className
}: WorkflowNodeProperties): React.ReactElement {
  return (
    <>
      <Handle
        type="target"
        position={Position.Top}
        className={cn(
          "!h-3 !w-3 !border-2 !border-background !bg-primary"
        )}
      />

      <div
        className={cn(
          "workflow-node-shadow relative min-w-[320px]",
          "rounded-2xl border border-border",
          "bg-card/95 p-5 backdrop-blur-sm",
          "transition-all duration-300",
          "hover:border-primary/40",
          selected &&
            "border-primary ring-2 ring-primary/30",
          className
        )}
      >
        <div
          className={cn(
            "absolute inset-x-0 top-0 h-[2px]",
            "bg-gradient-to-r from-primary/0 via-primary to-cyan-400/0",
            data.status === "RUNNING" &&
              "animate-pulse-soft"
          )}
        />

        <div
          className={cn(
            "space-y-4"
          )}
        >
          <div
            className={cn(
              "flex items-start justify-between gap-4"
            )}
          >
            <div
              className={cn(
                "flex min-w-0 items-start gap-3"
              )}
            >
              <div
                className={cn(
                  "mt-0.5 flex h-11 w-11 shrink-0 items-center justify-center",
                  "rounded-xl border border-primary/20",
                  "bg-primary/10"
                )}
              >
                {resolveStatusIcon(
                  data.status
                )}
              </div>

              <div
                className={cn(
                  "min-w-0 space-y-2"
                )}
              >
                <div
                  className={cn(
                    "flex flex-wrap items-center gap-2"
                  )}
                >
                  <h3
                    className={cn(
                      "truncate text-base font-semibold tracking-tight"
                    )}
                  >
                    {data.label}
                  </h3>

                  <AgentStatusBadge
                    status={data.status}
                    pulse
                  />
                </div>

                <div
                  className={cn(
                    "flex flex-wrap items-center gap-2"
                  )}
                >
                  <Badge variant="outline">
                    {data.agent}
                  </Badge>

                  {data.stage ? (
                    <Badge variant="secondary">
                      {data.stage}
                    </Badge>
                  ) : null}
                </div>
              </div>
            </div>
          </div>

          {data.description ? (
            <p
              className={cn(
                "text-sm leading-7 text-muted-foreground"
              )}
            >
              {data.description}
            </p>
          ) : null}

          <div
            className={cn(
              "grid grid-cols-2 gap-3"
            )}
          >
            <div
              className={cn(
                "rounded-xl border border-border",
                "bg-background/50 p-3"
              )}
            >
              <div
                className={cn(
                  "text-xs uppercase tracking-wide text-muted-foreground"
                )}
              >
                Execution Time
              </div>

              <div
                className={cn(
                  "mt-2 text-sm font-medium"
                )}
              >
                {data.executionTime ??
                  "Pending"}
              </div>
            </div>

            <div
              className={cn(
                "rounded-xl border border-border",
                "bg-background/50 p-3"
              )}
            >
              <div
                className={cn(
                  "text-xs uppercase tracking-wide text-muted-foreground"
                )}
              >
                Retry Count
              </div>

              <div
                className={cn(
                  "mt-2 text-sm font-medium"
                )}
              >
                {data.retryCount ?? 0}
              </div>
            </div>
          </div>

          {data.governance &&
          data.governance.length > 0 ? (
            <div
              className={cn(
                "space-y-2"
              )}
            >
              <div
                className={cn(
                  "text-xs font-medium uppercase tracking-wide text-muted-foreground"
                )}
              >
                Governance Controls
              </div>

              <div
                className={cn(
                  "flex flex-wrap gap-2"
                )}
              >
                {data.governance.map(
                  (rule) => {
                    return (
                      <Badge
                        key={`${data.id}-${rule}`}
                        variant="terminal"
                      >
                        {rule}
                      </Badge>
                    );
                  }
                )}
              </div>
            </div>
          ) : null}

          {data.escalationRequired ? (
            <div
              className={cn(
                "flex items-start gap-3 rounded-xl",
                "border border-audit-danger/30",
                "bg-audit-danger/10 p-4"
              )}
            >
              <ShieldAlert
                className={cn(
                  "mt-0.5 h-5 w-5 shrink-0 text-audit-danger"
                )}
              />

              <div
                className={cn(
                  "space-y-1"
                )}
              >
                <p
                  className={cn(
                    "text-sm font-medium text-audit-danger"
                  )}
                >
                  Escalation Required
                </p>

                <p
                  className={cn(
                    "text-sm text-muted-foreground"
                  )}
                >
                  Governance review or operational
                  approval is required before
                  workflow continuation.
                </p>
              </div>
            </div>
          ) : null}
        </div>
      </div>

      <Handle
        type="source"
        position={Position.Bottom}
        className={cn(
          "!h-3 !w-3 !border-2 !border-background !bg-primary"
        )}
      />
    </>
  );
}

export default WorkflowNode;