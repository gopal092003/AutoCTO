"use client";

import * as React from "react";

import {
  AlertTriangle,
  CheckCircle2,
  Clock3,
  GitBranch,
  Loader2,
  ShieldAlert,
  TerminalSquare
} from "lucide-react";

import { cn } from "@/lib/utils";

import {
  AgentStatusBadge,
  type AgentExecutionStatus
} from "@/components/agents/AgentStatusBadge";

import { Badge } from "@/components/common/Badge";

export interface AgentActivityEvent {
  readonly id: string;

  readonly agentName: string;

  readonly title: string;

  readonly description: string;

  readonly timestamp: string;

  readonly status: AgentExecutionStatus;

  readonly workflow?: string;

  readonly severity?:
    | "INFO"
    | "WARNING"
    | "CRITICAL";

  readonly metadata?: Record<
    string,
    string
  >;
}

export interface AgentActivityFeedProperties {
  readonly events: AgentActivityEvent[];

  readonly className?: string;

  readonly compact?: boolean;

  readonly loading?: boolean;
}

function resolveEventIcon(
  status: AgentExecutionStatus
): React.ReactNode {
  switch (status) {
    case "RUNNING":
      return (
        <Loader2 className="h-4 w-4 animate-spin text-workflow-running" />
      );

    case "COMPLETED":
      return (
        <CheckCircle2 className="h-4 w-4 text-audit-success" />
      );

    case "FAILED":
      return (
        <AlertTriangle className="h-4 w-4 text-audit-danger" />
      );

    case "ESCALATED":
      return (
        <ShieldAlert className="h-4 w-4 text-audit-danger" />
      );

    case "PAUSED":
      return (
        <Clock3 className="h-4 w-4 text-workflow-paused" />
      );

    default:
      return (
        <TerminalSquare className="h-4 w-4 text-primary" />
      );
  }
}

function resolveSeverityVariant(
  severity?: AgentActivityEvent["severity"]
):
  | "default"
  | "warning"
  | "danger"
  | "secondary" {
  switch (severity) {
    case "WARNING":
      return "warning";

    case "CRITICAL":
      return "danger";

    case "INFO":
    default:
      return "secondary";
  }
}

export function AgentActivityFeed({
  events,
  className,
  compact = false,
  loading = false
}: AgentActivityFeedProperties): React.ReactElement {
  return (
    <div
      className={cn(
        "rounded-2xl border border-border",
        "bg-card/80 backdrop-blur-sm",
        className
      )}
    >
      <div
        className={cn(
          "flex items-center justify-between",
          "border-b border-border px-6 py-4"
        )}
      >
        <div>
          <h3
            className={cn(
              "text-lg font-semibold tracking-tight"
            )}
          >
            Agent Activity Feed
          </h3>

          <p
            className={cn(
              "mt-1 text-sm text-muted-foreground"
            )}
          >
            Real-time operational execution events
          </p>
        </div>

        <Badge variant="terminal">
          Live Feed
        </Badge>
      </div>

      <div
        className={cn(
          "max-h-[720px] overflow-y-auto"
        )}
      >
        {loading ? (
          <div
            className={cn(
              "flex items-center justify-center py-16"
            )}
          >
            <Loader2
              className={cn(
                "h-6 w-6 animate-spin text-primary"
              )}
            />
          </div>
        ) : events.length === 0 ? (
          <div
            className={cn(
              "flex flex-col items-center justify-center gap-4",
              "px-6 py-16 text-center"
            )}
          >
            <TerminalSquare
              className={cn(
                "h-10 w-10 text-muted-foreground"
              )}
            />

            <div className="space-y-2">
              <h4
                className={cn(
                  "text-base font-medium"
                )}
              >
                No activity events available
              </h4>

              <p
                className={cn(
                  "text-sm text-muted-foreground"
                )}
              >
                Agent execution events will appear
                here once workflows begin running.
              </p>
            </div>
          </div>
        ) : (
          <div
            className={cn(
              "relative"
            )}
          >
            <div
              className={cn(
                "absolute bottom-0 left-[31px] top-0",
                "w-px bg-border"
              )}
            />

            <div
              className={cn(
                "divide-y divide-border"
              )}
            >
              {events.map((event) => {
                return (
                  <div
                    key={event.id}
                    className={cn(
                      "relative flex gap-4 px-6 py-5",
                      compact && "py-4"
                    )}
                  >
                    <div
                      className={cn(
                        "relative z-10 mt-1 flex h-7 w-7 shrink-0 items-center justify-center",
                        "rounded-full border border-border",
                        "bg-background"
                      )}
                    >
                      {resolveEventIcon(
                        event.status
                      )}
                    </div>

                    <div
                      className={cn(
                        "min-w-0 flex-1 space-y-3"
                      )}
                    >
                      <div
                        className={cn(
                          "flex flex-col gap-3",
                          "lg:flex-row lg:items-start lg:justify-between"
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
                            <h4
                              className={cn(
                                "text-sm font-semibold"
                              )}
                            >
                              {event.title}
                            </h4>

                            <AgentStatusBadge
                              status={
                                event.status
                              }
                            />

                            {event.severity ? (
                              <Badge
                                variant={resolveSeverityVariant(
                                  event.severity
                                )}
                              >
                                {
                                  event.severity
                                }
                              </Badge>
                            ) : null}
                          </div>

                          <p
                            className={cn(
                              "text-sm leading-7 text-muted-foreground"
                            )}
                          >
                            {
                              event.description
                            }
                          </p>
                        </div>

                        <div
                          className={cn(
                            "shrink-0 text-xs text-muted-foreground"
                          )}
                        >
                          {event.timestamp}
                        </div>
                      </div>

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
                          <Badge variant="outline">
                            {
                              event.agentName
                            }
                          </Badge>

                          {event.workflow ? (
                            <Badge variant="secondary">
                              <GitBranch className="mr-1 h-3 w-3" />

                              {
                                event.workflow
                              }
                            </Badge>
                          ) : null}
                        </div>

                        {event.metadata &&
                        Object.keys(
                          event.metadata
                        ).length > 0 ? (
                          <div
                            className={cn(
                              "flex flex-wrap items-center gap-2"
                            )}
                          >
                            {Object.entries(
                              event.metadata
                            ).map(
                              ([
                                key,
                                value
                              ]) => {
                                return (
                                  <div
                                    key={`${event.id}-${key}`}
                                    className={cn(
                                      "rounded-md border border-border",
                                      "bg-background/60 px-2 py-1",
                                      "text-xs text-muted-foreground"
                                    )}
                                  >
                                    <span className="font-medium text-foreground">
                                      {key}:
                                    </span>{" "}
                                    {value}
                                  </div>
                                );
                              }
                            )}
                          </div>
                        ) : null}
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default AgentActivityFeed;