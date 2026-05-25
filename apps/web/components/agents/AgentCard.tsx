"use client";

import * as React from "react";

import {
  Activity,
  AlertTriangle,
  ArrowRight,
  Clock3,
  Cpu,
  ShieldCheck,
  TerminalSquare
} from "lucide-react";

import { cn } from "@/lib/utils";

import {
  AgentStatusBadge,
  type AgentExecutionStatus
} from "@/components/agents/AgentStatusBadge";

import { Button } from "@/components/common/Button";

import { Badge } from "@/components/common/Badge";

export interface AgentMetric {
  readonly label: string;

  readonly value: string;
}

export interface AgentCardProperties {
  readonly id: string;

  readonly name: string;

  readonly role: string;

  readonly description: string;

  readonly status: AgentExecutionStatus;

  readonly lastExecutionAt?: string;

  readonly activeTask?: string;

  readonly metrics?: AgentMetric[];

  readonly tags?: string[];

  readonly escalationCount?: number;

  readonly executionCount?: number;

  readonly onOpen?: (agentId: string) => void;

  readonly className?: string;
}

export function AgentCard({
  id,
  name,
  role,
  description,
  status,
  lastExecutionAt,
  activeTask,
  metrics = [],
  tags = [],
  escalationCount = 0,
  executionCount = 0,
  onOpen,
  className
}: AgentCardProperties): React.ReactElement {
  return (
    <div
      className={cn(
        "group relative overflow-hidden",
        "rounded-2xl border border-border",
        "bg-card/80 backdrop-blur-sm",
        "transition-all duration-300",
        "hover:border-primary/40",
        "hover:shadow-workflow",
        className
      )}
    >
      <div
        className={cn(
          "absolute inset-x-0 top-0 h-[2px]",
          "bg-gradient-to-r from-primary/0 via-primary to-cyan-400/0",
          "opacity-60"
        )}
      />

      <div className="p-6">
        <div
          className={cn(
            "flex flex-col gap-5"
          )}
        >
          <div
            className={cn(
              "flex items-start justify-between gap-4"
            )}
          >
            <div
              className={cn(
                "flex min-w-0 items-start gap-4"
              )}
            >
              <div
                className={cn(
                  "flex h-14 w-14 shrink-0 items-center justify-center",
                  "rounded-xl border border-primary/20",
                  "bg-primary/10"
                )}
              >
                <Cpu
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
                <div
                  className={cn(
                    "flex flex-wrap items-center gap-2"
                  )}
                >
                  <h3
                    className={cn(
                      "truncate text-lg font-semibold tracking-tight"
                    )}
                  >
                    {name}
                  </h3>

                  <AgentStatusBadge
                    status={status}
                    pulse
                  />
                </div>

                <div
                  className={cn(
                    "flex flex-wrap items-center gap-2"
                  )}
                >
                  <Badge variant="outline">
                    {role}
                  </Badge>

                  <Badge variant="terminal">
                    Agent
                  </Badge>
                </div>
              </div>
            </div>

            <div
              className={cn(
                "hidden shrink-0 items-center gap-2 md:flex"
              )}
            >
              <Button
                variant="outline"
                size="sm"
                onClick={() => {
                  if (onOpen) {
                    onOpen(id);
                  }
                }}
                rightIcon={
                  <ArrowRight className="h-4 w-4" />
                }
              >
                Open
              </Button>
            </div>
          </div>

          <p
            className={cn(
              "line-clamp-3 text-sm leading-7 text-muted-foreground"
            )}
          >
            {description}
          </p>

          {activeTask ? (
            <div
              className={cn(
                "rounded-xl border border-border",
                "bg-background/60 p-4"
              )}
            >
              <div
                className={cn(
                  "mb-2 flex items-center gap-2"
                )}
              >
                <TerminalSquare
                  className={cn(
                    "h-4 w-4 text-primary"
                  )}
                />

                <span
                  className={cn(
                    "text-xs font-medium uppercase tracking-wide",
                    "text-muted-foreground"
                  )}
                >
                  Active Task
                </span>
              </div>

              <p
                className={cn(
                  "text-sm text-foreground"
                )}
              >
                {activeTask}
              </p>
            </div>
          ) : null}

          {metrics.length > 0 ? (
            <div
              className={cn(
                "grid grid-cols-2 gap-3 lg:grid-cols-4"
              )}
            >
              {metrics.map((metric) => {
                return (
                  <div
                    key={`${metric.label}-${metric.value}`}
                    className={cn(
                      "rounded-xl border border-border",
                      "bg-background/40 p-4"
                    )}
                  >
                    <p
                      className={cn(
                        "text-xs uppercase tracking-wide text-muted-foreground"
                      )}
                    >
                      {metric.label}
                    </p>

                    <p
                      className={cn(
                        "mt-2 text-lg font-semibold"
                      )}
                    >
                      {metric.value}
                    </p>
                  </div>
                );
              })}
            </div>
          ) : null}

          <div
            className={cn(
              "flex flex-col gap-4",
              "lg:flex-row lg:items-center lg:justify-between"
            )}
          >
            <div
              className={cn(
                "flex flex-wrap items-center gap-2"
              )}
            >
              {tags.map((tag) => {
                return (
                  <Badge
                    key={tag}
                    variant="secondary"
                  >
                    {tag}
                  </Badge>
                );
              })}
            </div>

            <div
              className={cn(
                "flex flex-wrap items-center gap-4 text-sm"
              )}
            >
              <div
                className={cn(
                  "flex items-center gap-2 text-muted-foreground"
                )}
              >
                <Activity className="h-4 w-4" />

                <span>
                  {executionCount} executions
                </span>
              </div>

              <div
                className={cn(
                  "flex items-center gap-2 text-muted-foreground"
                )}
              >
                <ShieldCheck className="h-4 w-4" />

                <span>
                  {escalationCount} escalations
                </span>
              </div>

              {lastExecutionAt ? (
                <div
                  className={cn(
                    "flex items-center gap-2 text-muted-foreground"
                  )}
                >
                  <Clock3 className="h-4 w-4" />

                  <span>
                    {lastExecutionAt}
                  </span>
                </div>
              ) : null}
            </div>
          </div>

          {status === "ESCALATED" ||
          status === "FAILED" ? (
            <div
              className={cn(
                "flex items-start gap-3 rounded-xl",
                "border border-audit-danger/30",
                "bg-audit-danger/10 p-4"
              )}
            >
              <AlertTriangle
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
                  Operational Attention Required
                </p>

                <p
                  className={cn(
                    "text-sm text-muted-foreground"
                  )}
                >
                  This agent requires governance review,
                  escalation handling, or operational
                  intervention before continuing execution.
                </p>
              </div>
            </div>
          ) : null}

          <div
            className={cn(
              "flex justify-end md:hidden"
            )}
          >
            <Button
              variant="outline"
              size="sm"
              onClick={() => {
                if (onOpen) {
                  onOpen(id);
                }
              }}
              rightIcon={
                <ArrowRight className="h-4 w-4" />
              }
            >
              Open Agent
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default AgentCard;