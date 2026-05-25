"use client";

import * as React from "react";

import {
  AlertTriangle,
  CheckCircle2,
  Clock3,
  GitBranch,
  ShieldAlert,
  TerminalSquare
} from "lucide-react";

import { cn } from "@/lib/utils";

import { Badge } from "@/components/common/Badge";

import type {
  AuditDecision,
  AuditSeverity
} from "@/components/audit/AuditEntry";

export interface AuditTimelineEvent {
  readonly id: string;

  readonly title: string;

  readonly description: string;

  readonly timestamp: string;

  readonly actor: string;

  readonly category: string;

  readonly severity: AuditSeverity;

  readonly decision?: AuditDecision;

  readonly workflow?: string;

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;
}

export interface AuditTimelineProperties {
  readonly events: AuditTimelineEvent[];

  readonly className?: string;

  readonly compact?: boolean;
}

function resolveSeverityStyles(
  severity: AuditSeverity
): {
  readonly badgeVariant:
    | "secondary"
    | "warning"
    | "danger"
    | "success";

  readonly icon: React.ReactNode;

  readonly lineClassName: string;
} {
  switch (severity) {
    case "CRITICAL":
      return {
        badgeVariant: "danger",

        icon: (
          <ShieldAlert className="h-4 w-4 text-audit-danger" />
        ),

        lineClassName:
          "bg-audit-danger"
      };

    case "HIGH":
      return {
        badgeVariant: "danger",

        icon: (
          <AlertTriangle className="h-4 w-4 text-audit-danger" />
        ),

        lineClassName:
          "bg-red-500"
      };

    case "MEDIUM":
      return {
        badgeVariant: "warning",

        icon: (
          <AlertTriangle className="h-4 w-4 text-audit-warning" />
        ),

        lineClassName:
          "bg-audit-warning"
      };

    case "LOW":
      return {
        badgeVariant: "secondary",

        icon: (
          <Clock3 className="h-4 w-4 text-muted-foreground" />
        ),

        lineClassName:
          "bg-muted-foreground"
      };

    case "INFO":
    default:
      return {
        badgeVariant: "success",

        icon: (
          <CheckCircle2 className="h-4 w-4 text-audit-success" />
        ),

        lineClassName:
          "bg-audit-success"
      };
  }
}

function resolveDecisionVariant(
  decision?: AuditDecision
):
  | "secondary"
  | "warning"
  | "danger"
  | "success"
  | "outline" {
  switch (decision) {
    case "APPROVED":
      return "success";

    case "REJECTED":
    case "ESCALATED":
      return "danger";

    case "CHANGES_REQUIRED":
      return "warning";

    case "PENDING":
      return "secondary";

    default:
      return "outline";
  }
}

export function AuditTimeline({
  events,
  className,
  compact = false
}: AuditTimelineProperties): React.ReactElement {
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
          "border-b border-border px-6 py-5"
        )}
      >
        <div
          className={cn(
            "flex flex-col gap-4",
            "lg:flex-row lg:items-center lg:justify-between"
          )}
        >
          <div>
            <h2
              className={cn(
                "text-2xl font-semibold tracking-tight"
              )}
            >
              Audit Timeline
            </h2>

            <p
              className={cn(
                "mt-2 text-sm leading-7 text-muted-foreground"
              )}
            >
              Deterministic governance evidence,
              operational decisions, compliance
              findings, and execution review
              chronology.
            </p>
          </div>

          <div
            className={cn(
              "flex flex-wrap items-center gap-2"
            )}
          >
            <Badge variant="terminal">
              {events.length} Events
            </Badge>

            <Badge variant="success">
              Audit Preservation Active
            </Badge>

            <Badge variant="outline">
              Replay Compatible
            </Badge>
          </div>
        </div>
      </div>

      {events.length === 0 ? (
        <div
          className={cn(
            "flex flex-col items-center justify-center gap-5",
            "px-6 py-20 text-center"
          )}
        >
          <div
            className={cn(
              "flex h-20 w-20 items-center justify-center",
              "rounded-2xl border border-border",
              "bg-background/40"
            )}
          >
            <TerminalSquare
              className={cn(
                "h-10 w-10 text-muted-foreground"
              )}
            />
          </div>

          <div
            className={cn(
              "space-y-2"
            )}
          >
            <h3
              className={cn(
                "text-lg font-medium"
              )}
            >
              No audit events available
            </h3>

            <p
              className={cn(
                "max-w-lg text-sm leading-7 text-muted-foreground"
              )}
            >
              Governance events, security
              validations, escalation records,
              and deterministic execution
              decisions will appear here once
              orchestration workflows begin.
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
              "absolute bottom-0 left-[43px] top-0 w-px bg-border"
            )}
          />

          <div
            className={cn(
              "divide-y divide-border"
            )}
          >
            {events.map((event) => {
              const styles =
                resolveSeverityStyles(
                  event.severity
                );

              return (
                <div
                  key={event.id}
                  className={cn(
                    "relative flex gap-5 px-6",
                    compact
                      ? "py-5"
                      : "py-7"
                  )}
                >
                  <div
                    className={cn(
                      "relative z-10 flex flex-col items-center"
                    )}
                  >
                    <div
                      className={cn(
                        "flex h-10 w-10 items-center justify-center rounded-full",
                        "border border-border bg-card shadow-sm"
                      )}
                    >
                      {styles.icon}
                    </div>

                    <div
                      className={cn(
                        "mt-2 h-full w-1 rounded-full",
                        styles.lineClassName
                      )}
                    />
                  </div>

                  <div
                    className={cn(
                      "min-w-0 flex-1 space-y-5"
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
                              "text-lg font-semibold tracking-tight"
                            )}
                          >
                            {event.title}
                          </h3>

                          <Badge
                            variant={
                              styles.badgeVariant
                            }
                          >
                            {
                              event.severity
                            }
                          </Badge>

                          {event.decision ? (
                            <Badge
                              variant={resolveDecisionVariant(
                                event.decision
                              )}
                            >
                              {
                                event.decision
                              }
                            </Badge>
                          ) : null}
                        </div>

                        <div
                          className={cn(
                            "flex flex-wrap items-center gap-2"
                          )}
                        >
                          <Badge variant="outline">
                            {
                              event.category
                            }
                          </Badge>

                          <Badge variant="terminal">
                            {
                              event.actor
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

                        <p
                          className={cn(
                            "max-w-4xl text-sm leading-7 text-muted-foreground"
                          )}
                        >
                          {
                            event.description
                          }
                        </p>
                      </div>

                      <div
                        className={cn(
                          "shrink-0 rounded-xl border border-border",
                          "bg-background/50 px-4 py-3"
                        )}
                      >
                        <div
                          className={cn(
                            "text-xs uppercase tracking-wide text-muted-foreground"
                          )}
                        >
                          Timestamp
                        </div>

                        <div
                          className={cn(
                            "mt-2 font-mono text-sm"
                          )}
                        >
                          {
                            event.timestamp
                          }
                        </div>
                      </div>
                    </div>

                    {event.metadata &&
                    Object.keys(
                      event.metadata
                    ).length > 0 ? (
                      <div
                        className={cn(
                          "flex flex-wrap gap-2"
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
                                  "rounded-lg border border-border",
                                  "bg-background/50 px-3 py-2",
                                  "font-mono text-xs"
                                )}
                              >
                                <span className="text-primary">
                                  {key}
                                </span>

                                <span className="mx-1 text-muted-foreground">
                                  =
                                </span>

                                <span className="text-foreground">
                                  {String(
                                    value
                                  )}
                                </span>
                              </div>
                            );
                          }
                        )}
                      </div>
                    ) : null}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}

export default AuditTimeline;