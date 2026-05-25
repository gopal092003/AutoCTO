"use client";

import * as React from "react";

import {
  AlertTriangle,
  CheckCircle2,
  Clock3,
  Loader2,
  PauseCircle,
  ShieldAlert,
  XCircle
} from "lucide-react";

import { cn } from "@/lib/utils";

import { Badge } from "@/components/common/Badge";

export type AgentExecutionStatus =
  | "IDLE"
  | "PENDING"
  | "RUNNING"
  | "PAUSED"
  | "COMPLETED"
  | "FAILED"
  | "ESCALATED"
  | "BLOCKED";

export interface AgentStatusBadgeProperties {
  readonly status: AgentExecutionStatus;

  readonly className?: string;

  readonly pulse?: boolean;

  readonly showIcon?: boolean;
}

interface StatusConfiguration {
  readonly label: string;

  readonly badgeVariant:
    | "default"
    | "secondary"
    | "outline"
    | "success"
    | "warning"
    | "danger"
    | "running"
    | "paused"
    | "terminal";

  readonly icon: React.ReactNode;
}

const STATUS_CONFIGURATION: Record<
  AgentExecutionStatus,
  StatusConfiguration
> = {
  IDLE: {
    label: "Idle",

    badgeVariant: "secondary",

    icon: (
      <Clock3 className="h-3.5 w-3.5" />
    )
  },

  PENDING: {
    label: "Pending",

    badgeVariant: "warning",

    icon: (
      <Clock3 className="h-3.5 w-3.5" />
    )
  },

  RUNNING: {
    label: "Running",

    badgeVariant: "running",

    icon: (
      <Loader2 className="h-3.5 w-3.5 animate-spin" />
    )
  },

  PAUSED: {
    label: "Paused",

    badgeVariant: "paused",

    icon: (
      <PauseCircle className="h-3.5 w-3.5" />
    )
  },

  COMPLETED: {
    label: "Completed",

    badgeVariant: "success",

    icon: (
      <CheckCircle2 className="h-3.5 w-3.5" />
    )
  },

  FAILED: {
    label: "Failed",

    badgeVariant: "danger",

    icon: (
      <XCircle className="h-3.5 w-3.5" />
    )
  },

  ESCALATED: {
    label: "Escalated",

    badgeVariant: "danger",

    icon: (
      <ShieldAlert className="h-3.5 w-3.5" />
    )
  },

  BLOCKED: {
    label: "Blocked",

    badgeVariant: "warning",

    icon: (
      <AlertTriangle className="h-3.5 w-3.5" />
    )
  }
};

export function AgentStatusBadge({
  status,
  className,
  pulse = false,
  showIcon = true
}: AgentStatusBadgeProperties): React.ReactElement {
  const configuration =
    STATUS_CONFIGURATION[status];

  return (
    <Badge
      variant={configuration.badgeVariant}
      className={cn(
        "gap-1.5 px-2.5 py-1",
        pulse &&
          status === "RUNNING" &&
          "animate-pulse-soft",
        className
      )}
    >
      {showIcon
        ? configuration.icon
        : null}

      <span>{configuration.label}</span>
    </Badge>
  );
}

export default AgentStatusBadge;