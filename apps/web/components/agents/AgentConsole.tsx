"use client";

import * as React from "react";

import {
  AlertTriangle,
  CheckCircle2,
  Copy,
  Download,
  Loader2,
  ShieldAlert,
  TerminalSquare,
  Trash2
} from "lucide-react";

import { cn } from "@/lib/utils";

import { Button } from "@/components/common/Button";

import { Badge } from "@/components/common/Badge";

export type ConsoleLogLevel =
  | "INFO"
  | "DEBUG"
  | "WARN"
  | "ERROR"
  | "SUCCESS"
  | "SECURITY";

export interface ConsoleEntry {
  readonly id: string;

  readonly timestamp: string;

  readonly level: ConsoleLogLevel;

  readonly source: string;

  readonly message: string;

  readonly metadata?: Record<
    string,
    string | number
  >;
}

export interface AgentConsoleProperties {
  readonly title?: string;

  readonly entries: ConsoleEntry[];

  readonly loading?: boolean;

  readonly autoScroll?: boolean;

  readonly maxHeight?: string;

  readonly className?: string;

  readonly onClear?: () => void;
}

function resolveLevelStyles(
  level: ConsoleLogLevel
): {
  readonly badge:
    | "secondary"
    | "warning"
    | "danger"
    | "success"
    | "terminal";

  readonly icon: React.ReactNode;

  readonly lineClassName: string;
} {
  switch (level) {
    case "SUCCESS":
      return {
        badge: "success",

        icon: (
          <CheckCircle2 className="h-3.5 w-3.5" />
        ),

        lineClassName:
          "border-l-audit-success"
      };

    case "WARN":
      return {
        badge: "warning",

        icon: (
          <AlertTriangle className="h-3.5 w-3.5" />
        ),

        lineClassName:
          "border-l-audit-warning"
      };

    case "ERROR":
      return {
        badge: "danger",

        icon: (
          <AlertTriangle className="h-3.5 w-3.5" />
        ),

        lineClassName:
          "border-l-audit-danger"
      };

    case "SECURITY":
      return {
        badge: "danger",

        icon: (
          <ShieldAlert className="h-3.5 w-3.5" />
        ),

        lineClassName:
          "border-l-red-500"
      };

    case "DEBUG":
      return {
        badge: "secondary",

        icon: (
          <TerminalSquare className="h-3.5 w-3.5" />
        ),

        lineClassName:
          "border-l-cyan-500"
      };

    case "INFO":
    default:
      return {
        badge: "terminal",

        icon: (
          <TerminalSquare className="h-3.5 w-3.5" />
        ),

        lineClassName:
          "border-l-primary"
      };
  }
}

export function AgentConsole({
  title = "Execution Console",
  entries,
  loading = false,
  autoScroll = true,
  maxHeight = "700px",
  className,
  onClear
}: AgentConsoleProperties): React.ReactElement {
  const scrollReference =
    React.useRef<HTMLDivElement | null>(null);

  const handleCopyLogs =
    async (): Promise<void> => {
      const output = entries
        .map((entry) => {
          return `[${entry.timestamp}] [${entry.level}] [${entry.source}] ${entry.message}`;
        })
        .join("\n");

      try {
        await navigator.clipboard.writeText(
          output
        );
      } catch (error) {
        console.error(
          "Failed to copy console logs:",
          error
        );
      }
    };

  const handleDownloadLogs = (): void => {
    const output = entries
      .map((entry) => {
        return JSON.stringify(
          entry,
          null,
          2
        );
      })
      .join("\n");

    const blob = new Blob([output], {
      type: "text/plain"
    });

    const objectUrl =
      URL.createObjectURL(blob);

    const link =
      document.createElement("a");

    link.href = objectUrl;

    link.download =
      "autocto-agent-console.log";

    link.click();

    URL.revokeObjectURL(objectUrl);
  };

  React.useEffect(() => {
    if (
      autoScroll &&
      scrollReference.current
    ) {
      scrollReference.current.scrollTop =
        scrollReference.current
          .scrollHeight;
    }
  }, [entries, autoScroll]);

  return (
    <div
      className={cn(
        "overflow-hidden rounded-2xl border border-border",
        "bg-terminal text-terminal-foreground",
        "shadow-terminal",
        className
      )}
    >
      <div
        className={cn(
          "flex flex-col gap-4 border-b border-border",
          "bg-background/20 px-5 py-4",
          "lg:flex-row lg:items-center lg:justify-between"
        )}
      >
        <div
          className={cn(
            "flex items-center gap-3"
          )}
        >
          <div
            className={cn(
              "flex h-10 w-10 items-center justify-center",
              "rounded-lg border border-border",
              "bg-background/40"
            )}
          >
            <TerminalSquare
              className={cn(
                "h-5 w-5 text-primary"
              )}
            />
          </div>

          <div>
            <h3
              className={cn(
                "font-semibold tracking-tight"
              )}
            >
              {title}
            </h3>

            <p
              className={cn(
                "text-sm text-muted-foreground"
              )}
            >
              Deterministic execution event stream
            </p>
          </div>
        </div>

        <div
          className={cn(
            "flex flex-wrap items-center gap-2"
          )}
        >
          <Badge variant="terminal">
            {entries.length} entries
          </Badge>

          <Button
            variant="ghost"
            size="icon"
            onClick={handleCopyLogs}
            aria-label="Copy logs"
          >
            <Copy className="h-4 w-4" />
          </Button>

          <Button
            variant="ghost"
            size="icon"
            onClick={handleDownloadLogs}
            aria-label="Download logs"
          >
            <Download className="h-4 w-4" />
          </Button>

          {onClear ? (
            <Button
              variant="ghost"
              size="icon"
              onClick={onClear}
              aria-label="Clear logs"
            >
              <Trash2 className="h-4 w-4" />
            </Button>
          ) : null}
        </div>
      </div>

      <div
        ref={scrollReference}
        className={cn(
          "overflow-auto"
        )}
        style={{
          maxHeight
        }}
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
        ) : entries.length === 0 ? (
          <div
            className={cn(
              "flex flex-col items-center justify-center gap-4",
              "px-6 py-20 text-center"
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
                  "font-medium"
                )}
              >
                No console activity
              </h4>

              <p
                className={cn(
                  "text-sm text-muted-foreground"
                )}
              >
                Runtime execution logs will appear
                once workflows are initiated.
              </p>
            </div>
          </div>
        ) : (
          <div
            className={cn(
              "font-mono text-sm"
            )}
          >
            {entries.map((entry) => {
              const styles =
                resolveLevelStyles(
                  entry.level
                );

              return (
                <div
                  key={entry.id}
                  className={cn(
                    "border-l-2 border-b border-border/40",
                    "px-5 py-4 transition-colors",
                    "hover:bg-background/10",
                    styles.lineClassName
                  )}
                >
                  <div
                    className={cn(
                      "flex flex-col gap-3"
                    )}
                  >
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
                        <Badge
                          variant={
                            styles.badge
                          }
                          className="gap-1"
                        >
                          {styles.icon}

                          {entry.level}
                        </Badge>

                        <Badge variant="outline">
                          {entry.source}
                        </Badge>

                        <span
                          className={cn(
                            "text-xs text-muted-foreground"
                          )}
                        >
                          {
                            entry.timestamp
                          }
                        </span>
                      </div>
                    </div>

                    <div
                      className={cn(
                        "overflow-x-auto"
                      )}
                    >
                      <pre
                        className={cn(
                          "whitespace-pre-wrap break-words",
                          "leading-7 text-terminal-foreground"
                        )}
                      >
                        {entry.message}
                      </pre>
                    </div>

                    {entry.metadata &&
                    Object.keys(
                      entry.metadata
                    ).length > 0 ? (
                      <div
                        className={cn(
                          "flex flex-wrap items-center gap-2"
                        )}
                      >
                        {Object.entries(
                          entry.metadata
                        ).map(
                          ([
                            key,
                            value
                          ]) => {
                            return (
                              <div
                                key={`${entry.id}-${key}`}
                                className={cn(
                                  "rounded-md border border-border",
                                  "bg-background/20 px-2 py-1",
                                  "text-xs text-muted-foreground"
                                )}
                              >
                                <span className="text-foreground">
                                  {key}
                                </span>
                                :{" "}
                                {String(
                                  value
                                )}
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
        )}
      </div>
    </div>
  );
}

export default AgentConsole;