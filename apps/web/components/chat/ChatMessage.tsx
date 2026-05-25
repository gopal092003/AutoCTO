"use client";

import * as React from "react";

import {
  Clock3,
  Copy,
  ShieldAlert,
  TerminalSquare
} from "lucide-react";

import { cn } from "@/lib/utils";

import { Button } from "@/components/common/Button";

import { Badge } from "@/components/common/Badge";

import {
  AgentAvatar,
  type AutoCTOAgentType
} from "@/components/chat/AgentAvatar";

export type ChatMessageRole =
  | "SYSTEM"
  | "USER"
  | "AGENT"
  | "ESCALATION";

export interface ChatMessageAttachment {
  readonly id: string;

  readonly label: string;

  readonly type:
    | "LOG"
    | "REPORT"
    | "JSON"
    | "MARKDOWN"
    | "ARTIFACT";
}

export interface ChatMessageProperties {
  readonly id: string;

  readonly role: ChatMessageRole;

  readonly content: string;

  readonly timestamp: string;

  readonly agentName?: string;

  readonly agentType?: AutoCTOAgentType;

  readonly status?: string;

  readonly deterministic?: boolean;

  readonly escalation?: boolean;

  readonly auditTracked?: boolean;

  readonly attachments?: ChatMessageAttachment[];

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;

  readonly className?: string;
}

function resolveRoleStyles(
  role: ChatMessageRole
): {
  readonly containerClassName: string;

  readonly bubbleClassName: string;

  readonly alignmentClassName: string;
} {
  switch (role) {
    case "USER":
      return {
        containerClassName:
          "justify-end",

        bubbleClassName:
          "border-primary/30 bg-primary/10",

        alignmentClassName:
          "items-end text-right"
      };

    case "ESCALATION":
      return {
        containerClassName:
          "justify-start",

        bubbleClassName:
          "border-audit-danger/30 bg-audit-danger/10",

        alignmentClassName:
          "items-start text-left"
      };

    case "SYSTEM":
      return {
        containerClassName:
          "justify-start",

        bubbleClassName:
          "border-border bg-background/60",

        alignmentClassName:
          "items-start text-left"
      };

    case "AGENT":
    default:
      return {
        containerClassName:
          "justify-start",

        bubbleClassName:
          "border-primary/20 bg-card/80",

        alignmentClassName:
          "items-start text-left"
      };
  }
}

export function ChatMessage({
  id,
  role,
  content,
  timestamp,
  agentName = "AutoCTO",
  agentType = "SYSTEM",
  status,
  deterministic = true,
  escalation = false,
  auditTracked = true,
  attachments = [],
  metadata,
  className
}: ChatMessageProperties): React.ReactElement {
  const styles =
    resolveRoleStyles(role);

  const handleCopy =
    async (): Promise<void> => {
      try {
        await navigator.clipboard.writeText(
          content
        );
      } catch (error) {
        console.error(
          "Failed to copy chat message:",
          error
        );
      }
    };

  return (
    <div
      className={cn(
        "flex w-full",
        styles.containerClassName,
        className
      )}
    >
      <div
        className={cn(
          "flex max-w-4xl gap-4",
          role === "USER" &&
            "flex-row-reverse"
        )}
      >
        {role !== "USER" ? (
          <AgentAvatar
            name={agentName}
            type={agentType}
            showLabel={false}
            animated={
              status === "RUNNING"
            }
          />
        ) : null}

        <div
          className={cn(
            "flex min-w-0 flex-1 flex-col gap-3",
            styles.alignmentClassName
          )}
        >
          <div
            className={cn(
              "flex flex-wrap items-center gap-2",
              role === "USER" &&
                "justify-end"
            )}
          >
            {role !== "USER" ? (
              <>
                <span
                  className={cn(
                    "text-sm font-semibold tracking-tight"
                  )}
                >
                  {agentName}
                </span>

                <Badge variant="outline">
                  {agentType}
                </Badge>
              </>
            ) : (
              <Badge variant="secondary">
                User
              </Badge>
            )}

            {status ? (
              <Badge variant="terminal">
                {status}
              </Badge>
            ) : null}

            {deterministic ? (
              <Badge variant="success">
                Deterministic
              </Badge>
            ) : null}

            {auditTracked ? (
              <Badge variant="outline">
                Audit Logged
              </Badge>
            ) : null}

            {escalation ? (
              <Badge variant="danger">
                Escalation
              </Badge>
            ) : null}
          </div>

          <div
            className={cn(
              "overflow-hidden rounded-2xl border p-5 shadow-sm backdrop-blur-sm",
              styles.bubbleClassName
            )}
          >
            <div
              className={cn(
                "space-y-5"
              )}
            >
              <div
                className={cn(
                  "overflow-x-auto"
                )}
              >
                <pre
                  className={cn(
                    "whitespace-pre-wrap break-words",
                    "font-sans text-sm leading-7 text-foreground"
                  )}
                >
                  {content}
                </pre>
              </div>

              {attachments.length > 0 ? (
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
                    Attachments
                  </div>

                  <div
                    className={cn(
                      "flex flex-wrap gap-2"
                    )}
                  >
                    {attachments.map(
                      (
                        attachment
                      ) => {
                        return (
                          <div
                            key={
                              attachment.id
                            }
                            className={cn(
                              "flex items-center gap-2 rounded-lg",
                              "border border-border bg-background/50 px-3 py-2"
                            )}
                          >
                            <TerminalSquare
                              className={cn(
                                "h-4 w-4 text-primary"
                              )}
                            />

                            <span
                              className={cn(
                                "text-sm"
                              )}
                            >
                              {
                                attachment.label
                              }
                            </span>

                            <Badge variant="secondary">
                              {
                                attachment.type
                              }
                            </Badge>
                          </div>
                        );
                      }
                    )}
                  </div>
                </div>
              ) : null}

              {metadata &&
              Object.keys(metadata)
                .length > 0 ? (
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
                    {Object.entries(
                      metadata
                    ).map(
                      ([
                        key,
                        value
                      ]) => {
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
                              {String(
                                value
                              )}
                            </span>
                          </div>
                        );
                      }
                    )}
                  </div>
                </div>
              ) : null}

              {escalation ? (
                <div
                  className={cn(
                    "flex items-start gap-3 rounded-xl",
                    "border border-audit-danger/30",
                    "bg-audit-danger/10 p-4"
                  )}
                >
                  <ShieldAlert
                    className={cn(
                      "mt-0.5 h-5 w-5 shrink-0 text-audit-danger"
                    )}
                  />

                  <div
                    className={cn(
                      "space-y-1"
                    )}
                  >
                    <div
                      className={cn(
                        "text-sm font-semibold text-audit-danger"
                      )}
                    >
                      Governance Escalation
                    </div>

                    <div
                      className={cn(
                        "text-sm leading-7 text-muted-foreground"
                      )}
                    >
                      Operational review,
                      policy validation, or
                      manual approval is
                      required before
                      workflow continuation.
                    </div>
                  </div>
                </div>
              ) : null}
            </div>
          </div>

          <div
            className={cn(
              "flex flex-wrap items-center gap-3 text-xs text-muted-foreground",
              role === "USER" &&
                "justify-end"
            )}
          >
            <div
              className={cn(
                "flex items-center gap-1.5"
              )}
            >
              <Clock3 className="h-3.5 w-3.5" />

              <span>{timestamp}</span>
            </div>

            <Button
              variant="ghost"
              size="icon"
              onClick={handleCopy}
              className="h-7 w-7"
            >
              <Copy className="h-3.5 w-3.5" />
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default ChatMessage;