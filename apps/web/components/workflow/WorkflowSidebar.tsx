"use client";

import * as React from "react";

import {
  Activity,
  AlertTriangle,
  BarChart3,
  Clock3,
  FileWarning,
  GitBranch,
  Layers3,
  ShieldCheck,
  TerminalSquare,
  Workflow
} from "lucide-react";

import { cn } from "@/lib/utils";

import { Badge } from "@/components/common/Badge";

import {
  AgentStatusBadge,
  type AgentExecutionStatus
} from "@/components/agents/AgentStatusBadge";

export interface WorkflowSidebarMetric {
  readonly label: string;

  readonly value: string;

  readonly status?: "healthy" | "warning" | "critical";
}

export interface WorkflowSidebarStage {
  readonly id: string;

  readonly name: string;

  readonly status: AgentExecutionStatus;

  readonly owner: string;

  readonly duration?: string;
}

export interface WorkflowSidebarProperties {
  readonly workflowName: string;

  readonly workflowVersion?: string;

  readonly workflowType?: string;

  readonly executionId?: string;

  readonly activeAgents?: number;

  readonly totalStages?: number;

  readonly completedStages?: number;

  readonly escalations?: number;

  readonly auditEvents?: number;

  readonly runtime?: string;

  readonly metrics?: WorkflowSidebarMetric[];

  readonly stages?: WorkflowSidebarStage[];

  readonly className?: string;
}

function resolveMetricStatusClassName(
  status?: WorkflowSidebarMetric["status"]
): string {
  switch (status) {
    case "healthy":
      return "text-audit-success";

    case "warning":
      return "text-audit-warning";

    case "critical":
      return "text-audit-danger";

    default:
      return "text-foreground";
  }
}

export function WorkflowSidebar({
  workflowName,
  workflowVersion = "v1.0.0",
  workflowType = "Deterministic Sequential",
  executionId,
  activeAgents = 0,
  totalStages = 0,
  completedStages = 0,
  escalations = 0,
  auditEvents = 0,
  runtime,
  metrics = [],
  stages = [],
  className
}: WorkflowSidebarProperties): React.ReactElement {
  const completionPercentage =
    totalStages > 0
      ? Math.round(
          (completedStages / totalStages) *
            100
        )
      : 0;

  return (
    <aside
      className={cn(
        "flex h-full flex-col gap-6",
        "rounded-2xl border border-border",
        "bg-card/80 p-6 backdrop-blur-sm",
        className
      )}
    >
      <div
        className={cn(
          "space-y-5"
        )}
      >
        <div
          className={cn(
            "flex items-start gap-4"
          )}
        >
          <div
            className={cn(
              "flex h-14 w-14 shrink-0 items-center justify-center",
              "rounded-2xl border border-primary/20",
              "bg-primary/10"
            )}
          >
            <Workflow
              className={cn(
                "h-7 w-7 text-primary"
              )}
            />
          </div>

          <div
            className={cn(
              "min-w-0 space-y-2"
            )}
          >
            <h2
              className={cn(
                "truncate text-xl font-semibold tracking-tight"
              )}
            >
              {workflowName}
            </h2>

            <div
              className={cn(
                "flex flex-wrap items-center gap-2"
              )}
            >
              <Badge variant="outline">
                {workflowVersion}
              </Badge>

              <Badge variant="terminal">
                {workflowType}
              </Badge>
            </div>
          </div>
        </div>

        {executionId ? (
          <div
            className={cn(
              "rounded-xl border border-border",
              "bg-background/50 p-4"
            )}
          >
            <div
              className={cn(
                "text-xs uppercase tracking-wide text-muted-foreground"
              )}
            >
              Execution ID
            </div>

            <div
              className={cn(
                "mt-2 break-all font-mono text-sm"
              )}
            >
              {executionId}
            </div>
          </div>
        ) : null}
      </div>

      <div
        className={cn(
          "space-y-4"
        )}
      >
        <div
          className={cn(
            "flex items-center justify-between"
          )}
        >
          <h3
            className={cn(
              "text-sm font-semibold uppercase tracking-wide text-muted-foreground"
            )}
          >
            Workflow Progress
          </h3>

          <span
            className={cn(
              "text-sm font-medium"
            )}
          >
            {completionPercentage}%
          </span>
        </div>

        <div
          className={cn(
            "h-3 overflow-hidden rounded-full",
            "bg-muted"
          )}
        >
          <div
            className={cn(
              "h-full rounded-full bg-primary",
              "transition-all duration-500"
            )}
            style={{
              width: `${completionPercentage}%`
            }}
          />
        </div>

        <div
          className={cn(
            "grid grid-cols-2 gap-3"
          )}
        >
          <div
            className={cn(
              "rounded-xl border border-border",
              "bg-background/50 p-4"
            )}
          >
            <div
              className={cn(
                "flex items-center gap-2 text-muted-foreground"
              )}
            >
              <Layers3 className="h-4 w-4" />

              <span className="text-xs uppercase tracking-wide">
                Stages
              </span>
            </div>

            <div
              className={cn(
                "mt-3 text-lg font-semibold"
              )}
            >
              {completedStages}/{totalStages}
            </div>
          </div>

          <div
            className={cn(
              "rounded-xl border border-border",
              "bg-background/50 p-4"
            )}
          >
            <div
              className={cn(
                "flex items-center gap-2 text-muted-foreground"
              )}
            >
              <Activity className="h-4 w-4" />

              <span className="text-xs uppercase tracking-wide">
                Agents
              </span>
            </div>

            <div
              className={cn(
                "mt-3 text-lg font-semibold"
              )}
            >
              {activeAgents}
            </div>
          </div>

          <div
            className={cn(
              "rounded-xl border border-border",
              "bg-background/50 p-4"
            )}
          >
            <div
              className={cn(
                "flex items-center gap-2 text-muted-foreground"
              )}
            >
              <FileWarning className="h-4 w-4" />

              <span className="text-xs uppercase tracking-wide">
                Escalations
              </span>
            </div>

            <div
              className={cn(
                "mt-3 text-lg font-semibold"
              )}
            >
              {escalations}
            </div>
          </div>

          <div
            className={cn(
              "rounded-xl border border-border",
              "bg-background/50 p-4"
            )}
          >
            <div
              className={cn(
                "flex items-center gap-2 text-muted-foreground"
              )}
            >
              <TerminalSquare className="h-4 w-4" />

              <span className="text-xs uppercase tracking-wide">
                Audit Events
              </span>
            </div>

            <div
              className={cn(
                "mt-3 text-lg font-semibold"
              )}
            >
              {auditEvents}
            </div>
          </div>
        </div>

        {runtime ? (
          <div
            className={cn(
              "flex items-center gap-3 rounded-xl",
              "border border-border bg-background/50 p-4"
            )}
          >
            <Clock3
              className={cn(
                "h-5 w-5 text-primary"
              )}
            />

            <div>
              <div
                className={cn(
                  "text-xs uppercase tracking-wide text-muted-foreground"
                )}
              >
                Runtime
              </div>

              <div
                className={cn(
                  "mt-1 text-sm font-medium"
                )}
              >
                {runtime}
              </div>
            </div>
          </div>
        ) : null}
      </div>

      {metrics.length > 0 ? (
        <div
          className={cn(
            "space-y-4"
          )}
        >
          <div
            className={cn(
              "flex items-center gap-2"
            )}
          >
            <BarChart3
              className={cn(
                "h-4 w-4 text-primary"
              )}
            />

            <h3
              className={cn(
                "text-sm font-semibold uppercase tracking-wide text-muted-foreground"
              )}
            >
              Runtime Metrics
            </h3>
          </div>

          <div
            className={cn(
              "space-y-3"
            )}
          >
            {metrics.map((metric) => {
              return (
                <div
                  key={`${metric.label}-${metric.value}`}
                  className={cn(
                    "flex items-center justify-between rounded-xl",
                    "border border-border bg-background/50 px-4 py-3"
                  )}
                >
                  <span
                    className={cn(
                      "text-sm text-muted-foreground"
                    )}
                  >
                    {metric.label}
                  </span>

                  <span
                    className={cn(
                      "text-sm font-semibold",
                      resolveMetricStatusClassName(
                        metric.status
                      )
                    )}
                  >
                    {metric.value}
                  </span>
                </div>
              );
            })}
          </div>
        </div>
      ) : null}

      {stages.length > 0 ? (
        <div
          className={cn(
            "flex min-h-0 flex-1 flex-col space-y-4"
          )}
        >
          <div
            className={cn(
              "flex items-center gap-2"
            )}
          >
            <GitBranch
              className={cn(
                "h-4 w-4 text-primary"
              )}
            />

            <h3
              className={cn(
                "text-sm font-semibold uppercase tracking-wide text-muted-foreground"
              )}
            >
              Stage Execution
            </h3>
          </div>

          <div
            className={cn(
              "flex flex-1 flex-col gap-3 overflow-y-auto pr-1"
            )}
          >
            {stages.map((stage) => {
              return (
                <div
                  key={stage.id}
                  className={cn(
                    "rounded-xl border border-border",
                    "bg-background/50 p-4"
                  )}
                >
                  <div
                    className={cn(
                      "flex items-start justify-between gap-3"
                    )}
                  >
                    <div
                      className={cn(
                        "space-y-2"
                      )}
                    >
                      <div
                        className={cn(
                          "text-sm font-medium"
                        )}
                      >
                        {stage.name}
                      </div>

                      <div
                        className={cn(
                          "flex flex-wrap items-center gap-2"
                        )}
                      >
                        <Badge variant="outline">
                          {stage.owner}
                        </Badge>

                        {stage.duration ? (
                          <Badge variant="secondary">
                            {stage.duration}
                          </Badge>
                        ) : null}
                      </div>
                    </div>

                    <AgentStatusBadge
                      status={stage.status}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      ) : null}

      <div
        className={cn(
          "rounded-2xl border border-primary/20",
          "bg-primary/5 p-5"
        )}
      >
        <div
          className={cn(
            "flex items-start gap-3"
          )}
        >
          <ShieldCheck
            className={cn(
              "mt-0.5 h-5 w-5 shrink-0 text-primary"
            )}
          />

          <div
            className={cn(
              "space-y-2"
            )}
          >
            <h4
              className={cn(
                "text-sm font-semibold"
              )}
            >
              Governance Validation
            </h4>

            <p
              className={cn(
                "text-sm leading-7 text-muted-foreground"
              )}
            >
              Workflow execution is operating
              under deterministic governance,
              audit traceability, rollback
              readiness, and escalation-aware
              orchestration controls.
            </p>
          </div>
        </div>
      </div>

      {escalations > 0 ? (
        <div
          className={cn(
            "rounded-2xl border border-audit-danger/30",
            "bg-audit-danger/10 p-5"
          )}
        >
          <div
            className={cn(
              "flex items-start gap-3"
            )}
          >
            <AlertTriangle
              className={cn(
                "mt-0.5 h-5 w-5 shrink-0 text-audit-danger"
              )}
            />

            <div
              className={cn(
                "space-y-2"
              )}
            >
              <h4
                className={cn(
                  "text-sm font-semibold text-audit-danger"
                )}
              >
                Operational Escalations Active
              </h4>

              <p
                className={cn(
                  "text-sm leading-7 text-muted-foreground"
                )}
              >
                One or more workflow stages
                require governance review,
                policy validation, or manual
                escalation handling.
              </p>
            </div>
          </div>
        </div>
      ) : null}
    </aside>
  );
}