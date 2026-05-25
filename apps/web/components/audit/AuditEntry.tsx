"use client";

import * as React from "react";

import {
  AlertTriangle,
  CheckCircle2,
  Clock3,
  FileSearch,
  ShieldAlert,
  TerminalSquare
} from "lucide-react";

import { cn } from "@/lib/utils";

import { Badge } from "@/components/common/Badge";

export type AuditSeverity =
  | "INFO"
  | "LOW"
  | "MEDIUM"
  | "HIGH"
  | "CRITICAL";

export type AuditDecision =
  | "APPROVED"
  | "REJECTED"
  | "CHANGES_REQUIRED"
  | "ESCALATED"
  | "PENDING";

export interface AuditEntryProperties {
  readonly id: string;

  readonly title: string;

  readonly description: string;

  readonly timestamp: string;

  readonly actor: string;

  readonly category: string;

  readonly severity: AuditSeverity;

  readonly decision?: AuditDecision;

  readonly evidence?: string[];

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;

  readonly className?: string;
}

function resolveSeverityConfiguration(
  severity: AuditSeverity
): {
  readonly badgeVariant:
    | "secondary"
    | "warning"
    | "danger"
    | "success";

  readonly icon: React.ReactNode;

  readonly borderClassName: string;
} {
  switch (severity) {
    case "CRITICAL":
      return {
        badgeVariant: "danger",

        icon: (
          <ShieldAlert className="h-4 w-4 text-audit-danger" />
        ),

        borderClassName:
          "border-audit-danger/40"
      };

    case "HIGH":
      return {
        badgeVariant: "danger",

        icon: (
          <AlertTriangle className="h-4 w-4 text-audit-danger" />
        ),

        borderClassName:
          "border-red-500/30"
      };

    case "MEDIUM":
      return {
        badgeVariant: "warning",

        icon: (
          <AlertTriangle className="h-4 w-4 text-audit-warning" />
        ),

        borderClassName:
          "border-audit-warning/40"
      };

    case "LOW":
      return {
        badgeVariant: "secondary",

        icon: (
          <Clock3 className="h-4 w-4 text-muted-foreground" />
        ),

        borderClassName:
          "border-border"
      };

    case "INFO":
    default:
      return {
        badgeVariant: "success",

        icon: (
          <CheckCircle2 className="h-4 w-4 text-audit-success" />
        ),

        borderClassName:
          "border-audit-success/30"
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

export function AuditEntry({
  id,
  title,
  description,
  timestamp,
  actor,
  category,
  severity,
  decision,
  evidence = [],
  metadata,
  className
}: AuditEntryProperties): React.ReactElement {
  const severityConfiguration =
    resolveSeverityConfiguration(
      severity
    );

  return (
    <div
      className={cn(
        "rounded-2xl border bg-card/80",
        "backdrop-blur-sm transition-all duration-300",
        "hover:border-primary/30 hover:shadow-workflow",
        severityConfiguration.borderClassName,
        className
      )}
    >
      <div className="p-6">
        <div
          className={cn(
            "space-y-5"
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
                  "mt-0.5 flex h-12 w-12 shrink-0 items-center justify-center",
                  "rounded-xl border border-border",
                  "bg-background/60"
                )}
              >
                {
                  severityConfiguration.icon
                }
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
                      "text-lg font-semibold tracking-tight"
                    )}
                  >
                    {title}
                  </h3>

                  <Badge
                    variant={
                      severityConfiguration.badgeVariant
                    }
                  >
                    {severity}
                  </Badge>

                  {decision ? (
                    <Badge
                      variant={resolveDecisionVariant(
                        decision
                      )}
                    >
                      {decision}
                    </Badge>
                  ) : null}
                </div>

                <div
                  className={cn(
                    "flex flex-wrap items-center gap-2"
                  )}
                >
                  <Badge variant="outline">
                    {category}
                  </Badge>

                  <Badge variant="terminal">
                    Audit Event
                  </Badge>
                </div>

                <p
                  className={cn(
                    "max-w-4xl text-sm leading-7 text-muted-foreground"
                  )}
                >
                  {description}
                </p>
              </div>
            </div>

            <div
              className={cn(
                "space-y-3 xl:text-right"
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
                  Timestamp
                </div>

                <div
                  className={cn(
                    "mt-2 font-mono text-sm"
                  )}
                >
                  {timestamp}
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
                  Actor
                </div>

                <div
                  className={cn(
                    "mt-2 text-sm font-medium"
                  )}
                >
                  {actor}
                </div>
              </div>
            </div>
          </div>

          {evidence.length > 0 ? (
            <div
              className={cn(
                "space-y-3 rounded-2xl border border-border",
                "bg-background/40 p-5"
              )}
            >
              <div
                className={cn(
                  "flex items-center gap-2"
                )}
              >
                <FileSearch
                  className={cn(
                    "h-4 w-4 text-primary"
                  )}
                />

                <h4
                  className={cn(
                    "text-sm font-semibold uppercase tracking-wide text-muted-foreground"
                  )}
                >
                  Audit Evidence
                </h4>
              </div>

              <div
                className={cn(
                  "space-y-2"
                )}
              >
                {evidence.map(
                  (item, index) => {
                    return (
                      <div
                        key={`${id}-evidence-${index}`}
                        className={cn(
                          "flex items-start gap-3 rounded-lg",
                          "border border-border bg-background/50 px-4 py-3"
                        )}
                      >
                        <TerminalSquare
                          className={cn(
                            "mt-0.5 h-4 w-4 shrink-0 text-primary"
                          )}
                        />

                        <span
                          className={cn(
                            "text-sm text-muted-foreground"
                          )}
                        >
                          {item}
                        </span>
                      </div>
                    );
                  }
                )}
              </div>
            </div>
          ) : null}

          {metadata &&
          Object.keys(metadata).length >
            0 ? (
            <div
              className={cn(
                "space-y-3"
              )}
            >
              <div
                className={cn(
                  "text-xs font-semibold uppercase tracking-wide text-muted-foreground"
                )}
              >
                Structured Metadata
              </div>

              <div
                className={cn(
                  "flex flex-wrap gap-2"
                )}
              >
                {Object.entries(metadata).map(
                  ([key, value]) => {
                    return (
                      <div
                        key={`${id}-${key}`}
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
                          {String(value)}
                        </span>
                      </div>
                    );
                  }
                )}
              </div>
            </div>
          ) : null}
        </div>
      </div>
    </div>
  );
}

export default AuditEntry;