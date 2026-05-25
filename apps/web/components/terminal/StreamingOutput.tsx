"use client";

import * as React from "react";

import {
  Loader2,
  PauseCircle,
  PlayCircle,
  ShieldAlert,
  TerminalSquare
} from "lucide-react";

import { cn } from "@/lib/utils";

import { Badge } from "@/components/common/Badge";

import { Button } from "@/components/common/Button";

import {
  TerminalLine,
  type TerminalLineLevel
} from "@/components/terminal/TerminalLine";

export interface StreamingOutputEntry {
  readonly id: string;

  readonly timestamp: string;

  readonly level: TerminalLineLevel;

  readonly source: string;

  readonly message: string;

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;
}

export interface StreamingOutputProperties {
  readonly title?: string;

  readonly entries: StreamingOutputEntry[];

  readonly isStreaming?: boolean;

  readonly paused?: boolean;

  readonly maxHeight?: string;

  readonly autoScroll?: boolean;

  readonly className?: string;

  readonly onPause?: () => void;

  readonly onResume?: () => void;

  readonly onClear?: () => void;
}

export function StreamingOutput({
  title = "Streaming Runtime Output",
  entries,
  isStreaming = false,
  paused = false,
  maxHeight = "720px",
  autoScroll = true,
  className,
  onPause,
  onResume,
  onClear
}: StreamingOutputProperties): React.ReactElement {
  const scrollReference =
    React.useRef<HTMLDivElement | null>(null);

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
            "flex items-start gap-4"
          )}
        >
          <div
            className={cn(
              "flex h-11 w-11 items-center justify-center",
              "rounded-xl border border-border",
              "bg-background/30"
            )}
          >
            {isStreaming ? (
              <Loader2
                className={cn(
                  "h-5 w-5 animate-spin text-primary"
                )}
              />
            ) : paused ? (
              <PauseCircle
                className={cn(
                  "h-5 w-5 text-audit-warning"
                )}
              />
            ) : (
              <TerminalSquare
                className={cn(
                  "h-5 w-5 text-primary"
                )}
              />
            )}
          </div>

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
              <h3
                className={cn(
                  "text-lg font-semibold tracking-tight"
                )}
              >
                {title}
              </h3>

              {isStreaming ? (
                <Badge
                  variant="running"
                  className="gap-1"
                >
                  <Loader2 className="h-3 w-3 animate-spin" />

                  Streaming
                </Badge>
              ) : paused ? (
                <Badge
                  variant="paused"
                  className="gap-1"
                >
                  <PauseCircle className="h-3 w-3" />

                  Paused
                </Badge>
              ) : (
                <Badge variant="terminal">
                  Idle
                </Badge>
              )}
            </div>

            <p
              className={cn(
                "text-sm text-muted-foreground"
              )}
            >
              Deterministic runtime event stream
              with governance-aware execution
              visibility and operational traceability.
            </p>
          </div>
        </div>

        <div
          className={cn(
            "flex flex-wrap items-center gap-2"
          )}
        >
          <Badge variant="outline">
            {entries.length} events
          </Badge>

          {isStreaming &&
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

          {onClear ? (
            <Button
              variant="ghost"
              size="sm"
              onClick={onClear}
            >
              Clear Output
            </Button>
          ) : null}
        </div>
      </div>

      <div
        ref={scrollReference}
        className={cn(
          "overflow-y-auto overflow-x-hidden"
        )}
        style={{
          maxHeight
        }}
      >
        {entries.length === 0 ? (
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
                "bg-background/20"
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
              <h4
                className={cn(
                  "text-lg font-medium"
                )}
              >
                No streaming output available
              </h4>

              <p
                className={cn(
                  "max-w-lg text-sm leading-7 text-muted-foreground"
                )}
              >
                Runtime logs, orchestration
                events, governance validations,
                escalation decisions, and workflow
                execution telemetry will appear
                here once execution begins.
              </p>
            </div>
          </div>
        ) : (
          <div
            className={cn(
              "divide-y divide-border/20"
            )}
          >
            {entries.map((entry) => {
              return (
                <TerminalLine
                  key={entry.id}
                  timestamp={
                    entry.timestamp
                  }
                  level={entry.level}
                  source={entry.source}
                  message={
                    entry.message
                  }
                  metadata={
                    entry.metadata
                  }
                />
              );
            })}
          </div>
        )}
      </div>

      <div
        className={cn(
          "border-t border-border",
          "bg-background/10 px-5 py-3"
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
            <Badge variant="terminal">
              Deterministic Runtime
            </Badge>

            <Badge variant="success">
              Audit Logging Enabled
            </Badge>

            <Badge variant="outline">
              Traceability Active
            </Badge>
          </div>

          <div
            className={cn(
              "flex items-center gap-2 text-xs text-muted-foreground"
            )}
          >
            <ShieldAlert className="h-4 w-4" />

            <span>
              Governance-aware execution
              telemetry preserved
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}

export default StreamingOutput;