"use client";

import * as React from "react";

import {
  AlertTriangle,
  CheckCircle2,
  Clock3,
  ShieldAlert,
  TerminalSquare
} from "lucide-react";

import { cn } from "@/lib/utils";

export type TerminalLineLevel =
  | "INFO"
  | "DEBUG"
  | "WARN"
  | "ERROR"
  | "SUCCESS"
  | "SECURITY"
  | "SYSTEM";

export interface TerminalLineProperties {
  readonly timestamp: string;

  readonly level: TerminalLineLevel;

  readonly source: string;

  readonly message: string;

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;

  readonly multiline?: boolean;

  readonly compact?: boolean;

  readonly className?: string;
}

function resolveLevelConfiguration(
  level: TerminalLineLevel
): {
  readonly borderClassName: string;

  readonly icon: React.ReactNode;

  readonly labelClassName: string;

  readonly messageClassName: string;
} {
  switch (level) {
    case "SUCCESS":
      return {
        borderClassName:
          "border-l-audit-success",

        icon: (
          <CheckCircle2 className="h-4 w-4 text-audit-success" />
        ),

        labelClassName:
          "text-audit-success",

        messageClassName:
          "text-terminal-foreground"
      };

    case "WARN":
      return {
        borderClassName:
          "border-l-audit-warning",

        icon: (
          <AlertTriangle className="h-4 w-4 text-audit-warning" />
        ),

        labelClassName:
          "text-audit-warning",

        messageClassName:
          "text-terminal-foreground"
      };

    case "ERROR":
      return {
        borderClassName:
          "border-l-audit-danger",

        icon: (
          <AlertTriangle className="h-4 w-4 text-audit-danger" />
        ),

        labelClassName:
          "text-audit-danger",

        messageClassName:
          "text-red-300"
      };

    case "SECURITY":
      return {
        borderClassName:
          "border-l-red-500",

        icon: (
          <ShieldAlert className="h-4 w-4 text-red-400" />
        ),

        labelClassName:
          "text-red-400",

        messageClassName:
          "text-red-200"
      };

    case "DEBUG":
      return {
        borderClassName:
          "border-l-cyan-500",

        icon: (
          <TerminalSquare className="h-4 w-4 text-cyan-400" />
        ),

        labelClassName:
          "text-cyan-400",

        messageClassName:
          "text-slate-300"
      };

    case "SYSTEM":
      return {
        borderClassName:
          "border-l-primary",

        icon: (
          <Clock3 className="h-4 w-4 text-primary" />
        ),

        labelClassName:
          "text-primary",

        messageClassName:
          "text-terminal-foreground"
      };

    case "INFO":
    default:
      return {
        borderClassName:
          "border-l-primary",

        icon: (
          <TerminalSquare className="h-4 w-4 text-primary" />
        ),

        labelClassName:
          "text-primary",

        messageClassName:
          "text-terminal-foreground"
      };
  }
}

export function TerminalLine({
  timestamp,
  level,
  source,
  message,
  metadata,
  multiline = true,
  compact = false,
  className
}: TerminalLineProperties): React.ReactElement {
  const configuration =
    resolveLevelConfiguration(level);

  return (
    <div
      className={cn(
        "border-l-2 border-b border-border/30",
        "bg-transparent",
        "transition-colors duration-200",
        "hover:bg-background/10",
        configuration.borderClassName,
        compact
          ? "px-3 py-2"
          : "px-4 py-3",
        className
      )}
    >
      <div
        className={cn(
          "flex flex-col gap-3"
        )}
      >
        <div
          className={cn(
            "flex flex-col gap-2",
            "xl:flex-row xl:items-center xl:justify-between"
          )}
        >
          <div
            className={cn(
              "flex flex-wrap items-center gap-3"
            )}
          >
            <div
              className={cn(
                "flex items-center gap-2"
              )}
            >
              {configuration.icon}

              <span
                className={cn(
                  "text-xs font-semibold uppercase tracking-wide",
                  configuration.labelClassName
                )}
              >
                {level}
              </span>
            </div>

            <div
              className={cn(
                "rounded-md border border-border",
                "bg-background/20 px-2 py-1",
                "text-xs text-muted-foreground"
              )}
            >
              {source}
            </div>
          </div>

          <div
            className={cn(
              "font-mono text-xs text-muted-foreground"
            )}
          >
            {timestamp}
          </div>
        </div>

        <div
          className={cn(
            "overflow-x-auto"
          )}
        >
          <pre
            className={cn(
              "font-mono text-sm leading-7",
              multiline
                ? "whitespace-pre-wrap break-words"
                : "truncate whitespace-nowrap",
              configuration.messageClassName
            )}
          >
            {message}
          </pre>
        </div>

        {metadata &&
        Object.keys(metadata).length >
          0 ? (
          <div
            className={cn(
              "flex flex-wrap items-center gap-2"
            )}
          >
            {Object.entries(metadata).map(
              ([key, value]) => {
                return (
                  <div
                    key={`${key}-${String(value)}`}
                    className={cn(
                      "rounded-md border border-border",
                      "bg-background/20 px-2 py-1",
                      "font-mono text-xs text-muted-foreground"
                    )}
                  >
                    <span className="text-foreground">
                      {key}
                    </span>
                    : {String(value)}
                  </div>
                );
              }
            )}
          </div>
        ) : null}
      </div>
    </div>
  );
}

export default TerminalLine;