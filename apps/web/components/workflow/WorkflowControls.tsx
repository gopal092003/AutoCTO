"use client";

import * as React from "react";

import {
  Pause,
  Play,
  RotateCcw,
  ShieldAlert,
  SkipForward,
  Square,
  Workflow
} from "lucide-react";

import { cn } from "@/lib/utils";

import { Button } from "@/components/common/Button";

import { Badge } from "@/components/common/Badge";

export type WorkflowExecutionState =
  | "IDLE"
  | "RUNNING"
  | "PAUSED"
  | "FAILED"
  | "COMPLETED"
  | "ESCALATED";

export interface WorkflowControlsProperties {
  readonly workflowName: string;

  readonly workflowVersion?: string;

  readonly executionState: WorkflowExecutionState;

  readonly executionId?: string;

  readonly activeStage?: string;

  readonly deterministicMode?: boolean;

  readonly governanceEnabled?: boolean;

  readonly rollbackReady?: boolean;

  readonly loading?: boolean;

  readonly className?: string;

  readonly onStart?: () => void;

  readonly onPause?: () => void;

  readonly onResume?: () => void;

  readonly onStop?: () => void;

  readonly onRetry?: () => void;

  readonly onRollback?: () => void;

  readonly onSkipStage?: () => void;
}

function resolveStateVariant(
  state: WorkflowExecutionState
):
  | "secondary"
  | "running"
  | "paused"
  | "success"
  | "danger" {
  switch (state) {
    case "RUNNING":
      return "running";

    case "PAUSED":
      return "paused";

    case "FAILED":
    case "ESCALATED":
      return "danger";

    case "COMPLETED":
      return "success";

    case "IDLE":
    default:
      return "secondary";
  }
}

export function WorkflowControls({
  workflowName,
  workflowVersion = "v1.0.0",
  executionState,
  executionId,
  activeStage,
  deterministicMode = true,
  governanceEnabled = true,
  rollbackReady = true,
  loading = false,
  className,
  onStart,
  onPause,
  onResume,
  onStop,
  onRetry,
  onRollback,
  onSkipStage
}: WorkflowControlsProperties): React.ReactElement {
  const isRunning =
    executionState === "RUNNING";

  const isPaused =
    executionState === "PAUSED";

  const isFailed =
    executionState === "FAILED";

  const isEscalated =
    executionState === "ESCALATED";

  const canStart =
    executionState === "IDLE" ||
    executionState === "COMPLETED";

  return (
    <div
      className={cn(
        "rounded-2xl border border-border",
        "bg-card/80 p-6 backdrop-blur-sm",
        className
      )}
    >
      <div
        className={cn(
          "flex flex-col gap-6"
        )}
      >
        <div
          className={cn(
            "flex flex-col gap-6",
            "xl:flex-row xl:items-start xl:justify-between"
          )}
        >
          <div
            className={cn(
              "space-y-4"
            )}
          >
            <div
              className={cn(
                "flex flex-wrap items-center gap-3"
              )}
            >
              <div
                className={cn(
                  "flex h-12 w-12 items-center justify-center",
                  "rounded-xl border border-primary/20",
                  "bg-primary/10"
                )}
              >
                <Workflow
                  className={cn(
                    "h-6 w-6 text-primary"
                  )}
                />
              </div>

              <div>
                <h2
                  className={cn(
                    "text-2xl font-semibold tracking-tight"
                  )}
                >
                  {workflowName}
                </h2>

                <div
                  className={cn(
                    "mt-2 flex flex-wrap items-center gap-2"
                  )}
                >
                  <Badge variant="outline">
                    {workflowVersion}
                  </Badge>

                  <Badge
                    variant={resolveStateVariant(
                      executionState
                    )}
                  >
                    {executionState}
                  </Badge>

                  {deterministicMode ? (
                    <Badge variant="terminal">
                      Deterministic
                    </Badge>
                  ) : null}

                  {governanceEnabled ? (
                    <Badge variant="success">
                      Governance Enabled
                    </Badge>
                  ) : null}

                  {rollbackReady ? (
                    <Badge variant="secondary">
                      Rollback Ready
                    </Badge>
                  ) : null}
                </div>
              </div>
            </div>

            <div
              className={cn(
                "flex flex-col gap-3",
                "lg:flex-row lg:flex-wrap lg:items-center"
              )}
            >
              {executionId ? (
                <div
                  className={cn(
                    "rounded-lg border border-border",
                    "bg-background/50 px-3 py-2"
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
                      "mt-1 font-mono text-sm"
                    )}
                  >
                    {executionId}
                  </div>
                </div>
              ) : null}

              {activeStage ? (
                <div
                  className={cn(
                    "rounded-lg border border-border",
                    "bg-background/50 px-3 py-2"
                  )}
                >
                  <div
                    className={cn(
                      "text-xs uppercase tracking-wide text-muted-foreground"
                    )}
                  >
                    Active Stage
                  </div>

                  <div
                    className={cn(
                      "mt-1 text-sm font-medium"
                    )}
                  >
                    {activeStage}
                  </div>
                </div>
              ) : null}
            </div>
          </div>

          <div
            className={cn(
              "flex flex-wrap items-center gap-3"
            )}
          >
            {canStart ? (
              <Button
                loading={loading}
                onClick={onStart}
                leftIcon={
                  <Play className="h-4 w-4" />
                }
              >
                Start Workflow
              </Button>
            ) : null}

            {isRunning ? (
              <>
                <Button
                  variant="outline"
                  loading={loading}
                  onClick={onPause}
                  leftIcon={
                    <Pause className="h-4 w-4" />
                  }
                >
                  Pause
                </Button>

                <Button
                  variant="destructive"
                  loading={loading}
                  onClick={onStop}
                  leftIcon={
                    <Square className="h-4 w-4" />
                  }
                >
                  Stop
                </Button>
              </>
            ) : null}

            {isPaused ? (
              <Button
                loading={loading}
                onClick={onResume}
                leftIcon={
                  <Play className="h-4 w-4" />
                }
              >
                Resume
              </Button>
            ) : null}

            {(isFailed ||
              isEscalated) && (
              <Button
                variant="warning"
                loading={loading}
                onClick={onRetry}
                leftIcon={
                  <RotateCcw className="h-4 w-4" />
                }
              >
                Retry Execution
              </Button>
            )}

            {rollbackReady ? (
              <Button
                variant="outline"
                loading={loading}
                onClick={onRollback}
                leftIcon={
                  <RotateCcw className="h-4 w-4" />
                }
              >
                Rollback
              </Button>
            ) : null}

            {isRunning ? (
              <Button
                variant="ghost"
                loading={loading}
                onClick={onSkipStage}
                leftIcon={
                  <SkipForward className="h-4 w-4" />
                }
              >
                Skip Stage
              </Button>
            ) : null}
          </div>
        </div>

        {(isFailed || isEscalated) && (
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
              <h3
                className={cn(
                  "font-semibold text-audit-danger"
                )}
              >
                Governance Escalation Required
              </h3>

              <p
                className={cn(
                  "text-sm leading-7 text-muted-foreground"
                )}
              >
                Workflow execution encountered
                operational, governance, or
                security validation failures.
                Manual review or escalation
                approval is required before
                execution continuation.
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default WorkflowControls;