"use client";

import * as React from "react";

import {
  BaseEdge,
  EdgeLabelRenderer,
  getBezierPath,
  type EdgeProps
} from "react-flow-renderer";

import {
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  Clock3,
  PauseCircle,
  ShieldAlert
} from "lucide-react";

import { cn } from "@/lib/utils";

import { Badge } from "@/components/common/Badge";

export type WorkflowEdgeStatus =
  | "PENDING"
  | "RUNNING"
  | "COMPLETED"
  | "FAILED"
  | "ESCALATED"
  | "PAUSED";

export interface WorkflowEdgeData {
  readonly label?: string;

  readonly status?: WorkflowEdgeStatus;

  readonly condition?: string;

  readonly executionTime?: string;

  readonly governanceRequired?: boolean;
}

function resolveEdgeColor(
  status?: WorkflowEdgeStatus
): string {
  switch (status) {
    case "RUNNING":
      return "#3B82F6";

    case "COMPLETED":
      return "#22C55E";

    case "FAILED":
      return "#EF4444";

    case "ESCALATED":
      return "#DC2626";

    case "PAUSED":
      return "#F59E0B";

    case "PENDING":
    default:
      return "#64748B";
  }
}

function resolveStatusIcon(
  status?: WorkflowEdgeStatus
): React.ReactNode {
  switch (status) {
    case "COMPLETED":
      return (
        <CheckCircle2 className="h-3.5 w-3.5" />
      );

    case "FAILED":
      return (
        <AlertTriangle className="h-3.5 w-3.5" />
      );

    case "ESCALATED":
      return (
        <ShieldAlert className="h-3.5 w-3.5" />
      );

    case "RUNNING":
      return (
        <ArrowRight className="h-3.5 w-3.5 animate-pulse" />
      );

    case "PAUSED":
      return (
        <PauseCircle className="h-3.5 w-3.5" />
      );

    case "PENDING":
    default:
      return (
        <Clock3 className="h-3.5 w-3.5" />
      );
  }
}

function resolveBadgeVariant(
  status?: WorkflowEdgeStatus
):
  | "secondary"
  | "warning"
  | "danger"
  | "success"
  | "running"
  | "paused" {
  switch (status) {
    case "COMPLETED":
      return "success";

    case "FAILED":
    case "ESCALATED":
      return "danger";

    case "RUNNING":
      return "running";

    case "PAUSED":
      return "paused";

    case "PENDING":
    default:
      return "secondary";
  }
}

export function WorkflowEdge({
  id,
  sourceX,
  sourceY,
  targetX,
  targetY,
  sourcePosition,
  targetPosition,
  markerEnd,
  selected,
  data
}: EdgeProps<WorkflowEdgeData>): React.ReactElement {
  const [
    edgePath,
    labelX,
    labelY
  ] = getBezierPath({
    sourceX,
    sourceY,
    targetX,
    targetY,
    sourcePosition,
    targetPosition
  });

  const edgeColor = resolveEdgeColor(
    data?.status
  );

  return (
    <>
      <BaseEdge
        id={id}
        path={edgePath}
        markerEnd={markerEnd}
        style={{
          stroke: edgeColor,

          strokeWidth: selected
            ? 3
            : 2,

          opacity:
            data?.status === "PENDING"
              ? 0.6
              : 1,

          transition:
            "all 200ms ease"
        }}
      />

      <EdgeLabelRenderer>
        <div
          className={cn(
            "absolute pointer-events-auto",
            "-translate-x-1/2 -translate-y-1/2"
          )}
          style={{
            transform: `translate(-50%, -50%) translate(${labelX}px, ${labelY}px)`
          }}
        >
          <div
            className={cn(
              "rounded-xl border border-border",
              "bg-card/95 px-3 py-2",
              "shadow-lg backdrop-blur-sm",
              "transition-all duration-200",
              selected &&
                "ring-2 ring-primary/30"
            )}
          >
            <div
              className={cn(
                "flex flex-col gap-2"
              )}
            >
              <div
                className={cn(
                  "flex items-center gap-2"
                )}
              >
                <Badge
                  variant={resolveBadgeVariant(
                    data?.status
                  )}
                  className="gap-1"
                >
                  {resolveStatusIcon(
                    data?.status
                  )}

                  {data?.status ??
                    "PENDING"}
                </Badge>

                {data?.governanceRequired ? (
                  <Badge variant="warning">
                    Governance
                  </Badge>
                ) : null}
              </div>

              {data?.label ? (
                <div
                  className={cn(
                    "text-xs font-medium text-foreground"
                  )}
                >
                  {data.label}
                </div>
              ) : null}

              {data?.condition ? (
                <div
                  className={cn(
                    "max-w-[240px] text-xs text-muted-foreground"
                  )}
                >
                  {data.condition}
                </div>
              ) : null}

              {data?.executionTime ? (
                <div
                  className={cn(
                    "text-[11px] uppercase tracking-wide text-muted-foreground"
                  )}
                >
                  Execution:{" "}
                  <span className="font-medium text-foreground">
                    {
                      data.executionTime
                    }
                  </span>
                </div>
              ) : null}
            </div>
          </div>
        </div>
      </EdgeLabelRenderer>
    </>
  );
}

export default WorkflowEdge;