"use client";

import * as React from "react";

import {
  Bot,
  Briefcase,
  Cpu,
  Eye,
  Rocket,
  ShieldCheck,
  UserCog
} from "lucide-react";

import { cn } from "@/lib/utils";

import {
  AgentStatusBadge,
  type AgentExecutionStatus
} from "@/components/agents/AgentStatusBadge";

export type AutoCTOAgentType =
  | "CEO"
  | "CTO"
  | "ENGINEER"
  | "SECURITY"
  | "DEVOPS"
  | "REVIEWER"
  | "SYSTEM";

export interface AgentAvatarProperties {
  readonly name: string;

  readonly type: AutoCTOAgentType;

  readonly status?: AgentExecutionStatus;

  readonly size?: "sm" | "md" | "lg" | "xl";

  readonly showStatus?: boolean;

  readonly showLabel?: boolean;

  readonly animated?: boolean;

  readonly className?: string;
}

function resolveAgentConfiguration(
  type: AutoCTOAgentType
): {
  readonly icon: React.ReactNode;

  readonly containerClassName: string;

  readonly glowClassName: string;

  readonly label: string;
} {
  switch (type) {
    case "CEO":
      return {
        icon: (
          <Briefcase className="h-6 w-6" />
        ),

        containerClassName:
          "border-blue-500/30 bg-blue-500/10 text-blue-400",

        glowClassName:
          "shadow-[0_0_30px_rgba(59,130,246,0.25)]",

        label: "CEO Agent"
      };

    case "CTO":
      return {
        icon: (
          <Cpu className="h-6 w-6" />
        ),

        containerClassName:
          "border-cyan-500/30 bg-cyan-500/10 text-cyan-400",

        glowClassName:
          "shadow-[0_0_30px_rgba(6,182,212,0.25)]",

        label: "CTO Agent"
      };

    case "ENGINEER":
      return {
        icon: (
          <Bot className="h-6 w-6" />
        ),

        containerClassName:
          "border-violet-500/30 bg-violet-500/10 text-violet-400",

        glowClassName:
          "shadow-[0_0_30px_rgba(139,92,246,0.25)]",

        label: "Engineer Agent"
      };

    case "SECURITY":
      return {
        icon: (
          <ShieldCheck className="h-6 w-6" />
        ),

        containerClassName:
          "border-red-500/30 bg-red-500/10 text-red-400",

        glowClassName:
          "shadow-[0_0_30px_rgba(239,68,68,0.25)]",

        label: "Security Agent"
      };

    case "DEVOPS":
      return {
        icon: (
          <Rocket className="h-6 w-6" />
        ),

        containerClassName:
          "border-emerald-500/30 bg-emerald-500/10 text-emerald-400",

        glowClassName:
          "shadow-[0_0_30px_rgba(16,185,129,0.25)]",

        label: "DevOps Agent"
      };

    case "REVIEWER":
      return {
        icon: (
          <Eye className="h-6 w-6" />
        ),

        containerClassName:
          "border-amber-500/30 bg-amber-500/10 text-amber-400",

        glowClassName:
          "shadow-[0_0_30px_rgba(245,158,11,0.25)]",

        label: "Reviewer Agent"
      };

    case "SYSTEM":
    default:
      return {
        icon: (
          <UserCog className="h-6 w-6" />
        ),

        containerClassName:
          "border-primary/30 bg-primary/10 text-primary",

        glowClassName:
          "shadow-[0_0_30px_rgba(59,130,246,0.20)]",

        label: "System Agent"
      };
  }
}

function resolveAvatarSize(
  size: NonNullable<
    AgentAvatarProperties["size"]
  >
): {
  readonly container: string;

  readonly icon: string;
} {
  switch (size) {
    case "sm":
      return {
        container: "h-10 w-10",

        icon: "h-4 w-4"
      };

    case "lg":
      return {
        container: "h-16 w-16",

        icon: "h-8 w-8"
      };

    case "xl":
      return {
        container: "h-20 w-20",

        icon: "h-10 w-10"
      };

    case "md":
    default:
      return {
        container: "h-12 w-12",

        icon: "h-6 w-6"
      };
  }
}

export function AgentAvatar({
  name,
  type,
  status,
  size = "md",
  showStatus = false,
  showLabel = false,
  animated = false,
  className
}: AgentAvatarProperties): React.ReactElement {
  const configuration =
    resolveAgentConfiguration(type);

  const sizing =
    resolveAvatarSize(size);

  return (
    <div
      className={cn(
        "flex items-center gap-3",
        className
      )}
    >
      <div
        className={cn(
          "relative shrink-0"
        )}
      >
        <div
          className={cn(
            "flex items-center justify-center rounded-2xl border",
            "transition-all duration-300",
            sizing.container,
            configuration.containerClassName,
            animated &&
              "animate-pulse-soft",
            configuration.glowClassName
          )}
        >
          <div
            className={cn(
              sizing.icon
            )}
          >
            {configuration.icon}
          </div>
        </div>

        {status ? (
          <div
            className={cn(
              "absolute -bottom-1 -right-1"
            )}
          >
            <div
              className={cn(
                "rounded-full border border-background bg-background p-0.5"
              )}
            >
              <div
                className={cn(
                  "h-3 w-3 rounded-full",
                  status ===
                    "RUNNING" &&
                    "bg-workflow-running",
                  status ===
                    "COMPLETED" &&
                    "bg-audit-success",
                  status ===
                    "FAILED" &&
                    "bg-audit-danger",
                  status ===
                    "ESCALATED" &&
                    "bg-audit-danger",
                  status ===
                    "PAUSED" &&
                    "bg-workflow-paused",
                  status ===
                    "PENDING" &&
                    "bg-audit-warning",
                  status ===
                    "IDLE" &&
                    "bg-muted-foreground",
                  status ===
                    "BLOCKED" &&
                    "bg-audit-warning"
                )}
              />
            </div>
          </div>
        ) : null}
      </div>

      {showLabel ? (
        <div
          className={cn(
            "min-w-0 space-y-1"
          )}
        >
          <div
            className={cn(
              "truncate text-sm font-semibold tracking-tight"
            )}
          >
            {name}
          </div>

          <div
            className={cn(
              "flex flex-wrap items-center gap-2"
            )}
          >
            <span
              className={cn(
                "text-xs text-muted-foreground"
              )}
            >
              {configuration.label}
            </span>

            {showStatus && status ? (
              <AgentStatusBadge
                status={status}
              />
            ) : null}
          </div>
        </div>
      ) : null}
    </div>
  );
}

export default AgentAvatar;