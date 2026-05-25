"use client";

import * as React from "react";

import {
  Activity,
  AlertTriangle,
  CheckCircle2,
  PauseCircle,
  PlayCircle,
  RotateCcw,
  ShieldAlert,
  TerminalSquare,
  Trash2
} from "lucide-react";

import { cn } from "@/lib/utils";

import { Badge } from "@/components/common/Badge";

import { Button } from "@/components/common/Button";

import {
  StreamingOutput,
  type StreamingOutputEntry
} from "@/components/terminal/StreamingOutput";

export interface TerminalProperties {
  readonly title?: string;

  readonly subtitle?: string;

  readonly entries: StreamingOutputEntry[];

  readonly connected?: boolean;

  readonly streaming?: boolean;

  readonly paused?: boolean;

  readonly sessionId?: string;

  readonly executionId?: string;

  readonly workflowName?: string;

  readonly className?: string;

  readonly maxHeight?: string;

  readonly autoScroll?: boolean;

  readonly onPause?: () => void;

  readonly onResume?: () => void;

  readonly onReconnect?: () => void;

  readonly onClear?: () => void;
}

export function Terminal({
  title = "AutoCTO Runtime Terminal",
  subtitle = "Deterministic orchestration telemetry stream",
  entries,
  connected = true,
  streaming = false,
  paused = false,
  sessionId,
  executionId,
  workflowName,
  className,
  maxHeight = "720px",
  autoScroll = true,
  onPause,
  onResume,
  onReconnect,
  onClear
}: TerminalProperties): React.ReactElement {
  const errorCount = React.useMemo(() => {
    return entries.filter((entry) => {
      return (
        entry.level === "ERROR" ||
        entry.level === "SECURITY"
      );
    }).length;
  }, [entries]);

  const warningCount = React.useMemo(() => {
    return entries.filter((entry) => {
      return entry.level === "WARN";
    }).length;
  }, [entries]);

  const successCount = React.useMemo(() => {
    return entries.filter((entry) => {
      return entry.level === "SUCCESS";
    }).length;
  }, [entries]);

  return (
    <div
      className={cn(
        "overflow-hidden rounded-2xl border border-border",
        "bg-card/80 backdrop-blur-sm",
        className
      )}
    >
      <div
        className={cn(
          "border-b border-border",
          "bg-background/40 px-6 py-5"
        )}
      >
        <div
          className={cn(
            "flex flex-col gap-6"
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
                  "flex h-14 w-14 shrink-0 items-center justify-center",
                  "rounded-2xl border border-primary/20",
                  "bg-primary/10"
                )}
              >
                <TerminalSquare
                  className={cn(
                    "h-7 w-7 text-primary"
                  )}
                />
              </div>

              <div
                className={cn(
                  "space-y-3"
                )}
              >
                <div>
                  <h2
                    className={cn(
                      "text-2xl font-semibold tracking-tight"
                    )}
                  >
                    {title}
                  </h2>

                  <p
                    className={cn(
                      "mt-2 text-sm text-muted-foreground"
                    )}
                  >
                    {subtitle}
                  </p>
                </div>

                <div
                  className={cn(
                    "flex flex-wrap items-center gap-2"
                  )}
                >
                  <Badge
                    variant={
                      connected
                        ? "success"
                        : "danger"
                    }
                    className="gap-1"
                  >
                    {connected ? (
                      <CheckCircle2 className="h-3 w-3" />
                    ) : (
                      <AlertTriangle className="h-3 w-3" />
                    )}

                    {connected
                      ? "Connected"
                      : "Disconnected"}
                  </Badge>

                  {streaming ? (
                    <Badge
                      variant="running"
                      className="gap-1"
                    >
                      <Activity className="h-3 w-3 animate-pulse" />

                      Streaming
                    </Badge>
                  ) : (
                    <Badge variant="secondary">
                      Idle
                    </Badge>
                  )}

                  {paused ? (
                    <Badge
                      variant="paused"
                      className="gap-1"
                    >
                      <PauseCircle className="h-3 w-3" />

                      Paused
                    </Badge>
                  ) : null}

                  <Badge variant="terminal">
                    Audit Logging Active
                  </Badge>

                  <Badge variant="outline">
                    Deterministic Runtime
                  </Badge>
                </div>
              </div>
            </div>

            <div
              className={cn(
                "flex flex-wrap items-center gap-3"
              )}
            >
              {streaming &&
              !paused ? (
                <Button
                  variant="outline"
                  size="sm"
                  onClick={onPause}
                  leftIcon={
                    <PauseCircle className="h-4 w-4" />
                  }
                >
                  Pause Stream
                </Button>
              ) : null}

              {paused ? (
                <Button
                  size="sm"
                  onClick={onResume}
                  leftIcon={
                    <PlayCircle className="h-4 w-4" />
                  }
                >
                  Resume Stream
                </Button>
              ) : null}

              {!connected ? (
                <Button
                  variant="outline"
                  size="sm"
                  onClick={onReconnect}
                  leftIcon={
                    <RotateCcw className="h-4 w-4" />
                  }
                >
                  Reconnect
                </Button>
              ) : null}

              {onClear ? (
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={onClear}
                  leftIcon={
                    <Trash2 className="h-4 w-4" />
                  }
                >
                  Clear Output
                </Button>
              ) : null}
            </div>
          </div>

          <div
            className={cn(
              "grid grid-cols-1 gap-4",
              "lg:grid-cols-2 xl:grid-cols-5"
            )}
          >
            <div
              className={cn(
                "rounded-xl border border-border",
                "bg-background/50 p-4"
              )}
            >
              <div
                className={cn(
                  "text-xs uppercase tracking-wide text-muted-foreground"
                )}
              >
                Session ID
              </div>

              <div
                className={cn(
                  "mt-2 truncate font-mono text-sm"
                )}
              >
                {sessionId ??
                  "runtime-session"}
              </div>
            </div>

            <div
              className={cn(
                "rounded-xl border border-border",
                "bg-background/50 p-4"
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
                  "mt-2 truncate font-mono text-sm"
                )}
              >
                {executionId ??
                  "execution-pending"}
              </div>
            </div>

            <div
              className={cn(
                "rounded-xl border border-border",
                "bg-background/50 p-4"
              )}
            >
              <div
                className={cn(
                  "text-xs uppercase tracking-wide text-muted-foreground"
                )}
              >
                Workflow
              </div>

              <div
                className={cn(
                  "mt-2 truncate text-sm font-medium"
                )}
              >
                {workflowName ??
                  "No workflow attached"}
              </div>
            </div>

            <div
              className={cn(
                "rounded-xl border border-border",
                "bg-background/50 p-4"
              )}
            >
              <div
                className={cn(
                  "flex items-center gap-2 text-xs uppercase tracking-wide text-muted-foreground"
                )}
              >
                <ShieldAlert className="h-3.5 w-3.5" />

                Warnings
              </div>

              <div
                className={cn(
                  "mt-2 text-lg font-semibold text-audit-warning"
                )}
              >
                {warningCount}
              </div>
            </div>

            <div
              className={cn(
                "rounded-xl border border-border",
                "bg-background/50 p-4"
              )}
            >
              <div
                className={cn(
                  "flex items-center gap-2 text-xs uppercase tracking-wide text-muted-foreground"
                )}
              >
                <AlertTriangle className="h-3.5 w-3.5" />

                Errors
              </div>

              <div
                className={cn(
                  "mt-2 flex items-center justify-between"
                )}
              >
                <span
                  className={cn(
                    "text-lg font-semibold text-audit-danger"
                  )}
                >
                  {errorCount}
                </span>

                <span
                  className={cn(
                    "text-xs text-audit-success"
                  )}
                >
                  {successCount} success
                </span>
              </div>
            </div>
          </div>

          {!connected ? (
            <div
              className={cn(
                "flex items-start gap-4 rounded-2xl",
                "border border-audit-danger/30",
                "bg-audit-danger/10 p-5"
              )}
            >
              <AlertTriangle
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
                  Runtime Connection Lost
                </h3>

                <p
                  className={cn(
                    "text-sm leading-7 text-muted-foreground"
                  )}
                >
                  Terminal streaming connectivity
                  was interrupted. Runtime events
                  may be delayed until orchestration
                  telemetry is re-established.
                </p>
              </div>
            </div>
          ) : null}
        </div>
      </div>

      <StreamingOutput
        entries={entries}
        isStreaming={streaming}
        paused={paused}
        maxHeight={maxHeight}
        autoScroll={autoScroll}
      />

      <div
        className={cn(
          "border-t border-border",
          "bg-background/20 px-6 py-4"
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
            <Badge variant="success">
              Policy Enforcement Enabled
            </Badge>

            <Badge variant="outline">
              Replay Compatible
            </Badge>

            <Badge variant="terminal">
              Structured Audit Evidence
            </Badge>
          </div>

          <div
            className={cn(
              "text-xs text-muted-foreground"
            )}
          >
            Operational telemetry retained for
            deterministic replay, escalation
            review, and governance traceability.
          </div>
        </div>
      </div>
    </div>
  );
}

export default Terminal;