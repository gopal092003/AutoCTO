"use client";

import * as React from "react";

import {
  Bot,
  MessageSquare,
  ShieldAlert,
  Sparkles
} from "lucide-react";

import { cn } from "@/lib/utils";

import { Badge } from "@/components/common/Badge";

import { Button } from "@/components/common/Button";

import {
  ChatInput,
  type ChatInputAttachment
} from "@/components/chat/ChatInput";

import {
  ChatMessage,
  type ChatMessageProperties
} from "@/components/chat/ChatMessage";

export interface AgentChatThreadProperties {
  readonly threadId: string;

  readonly title?: string;

  readonly subtitle?: string;

  readonly messages: ChatMessageProperties[];

  readonly input: string;

  readonly onInputChange: (
    value: string
  ) => void;

  readonly onSubmit: () => void;

  readonly onStop?: () => void;

  readonly loading?: boolean;

  readonly attachments?: ChatInputAttachment[];

  readonly deterministicMode?: boolean;

  readonly governanceEnabled?: boolean;

  readonly escalationAware?: boolean;

  readonly className?: string;

  readonly onAttach?: () => void;

  readonly onRemoveAttachment?: (
    attachmentId: string
  ) => void;

  readonly onClearThread?: () => void;
}

export function AgentChatThread({
  threadId,
  title = "AutoCTO Agent Coordination",
  subtitle = "Deterministic multi-agent orchestration communication thread",
  messages,
  input,
  onInputChange,
  onSubmit,
  onStop,
  loading = false,
  attachments = [],
  deterministicMode = true,
  governanceEnabled = true,
  escalationAware = true,
  className,
  onAttach,
  onRemoveAttachment,
  onClearThread
}: AgentChatThreadProperties): React.ReactElement {
  const scrollReference =
    React.useRef<HTMLDivElement | null>(
      null
    );

  React.useEffect(() => {
    if (!scrollReference.current) {
      return;
    }

    scrollReference.current.scrollTop =
      scrollReference.current
        .scrollHeight;
  }, [messages]);

  const escalationCount =
    React.useMemo(() => {
      return messages.filter(
        (message) =>
          message.escalation
      ).length;
    }, [messages]);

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
          "border-b border-border px-6 py-5"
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
                  "flex h-14 w-14 items-center justify-center",
                  "rounded-2xl border border-primary/20",
                  "bg-primary/10"
                )}
              >
                <Bot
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
                <div
                  className={cn(
                    "flex flex-wrap items-center gap-2"
                  )}
                >
                  <h2
                    className={cn(
                      "text-2xl font-semibold tracking-tight"
                    )}
                  >
                    {title}
                  </h2>

                  <Badge variant="terminal">
                    Thread Active
                  </Badge>

                  {deterministicMode ? (
                    <Badge variant="success">
                      Deterministic
                    </Badge>
                  ) : null}

                  {governanceEnabled ? (
                    <Badge variant="outline">
                      Governance Enabled
                    </Badge>
                  ) : null}
                </div>

                <p
                  className={cn(
                    "max-w-4xl text-sm leading-7 text-muted-foreground"
                  )}
                >
                  {subtitle}
                </p>
              </div>
            </div>

            <div
              className={cn(
                "flex flex-wrap items-center gap-3"
              )}
            >
              <Badge variant="secondary">
                {messages.length} messages
              </Badge>

              {escalationCount > 0 ? (
                <Badge variant="danger">
                  {escalationCount} escalations
                </Badge>
              ) : (
                <Badge variant="success">
                  No escalations
                </Badge>
              )}

              {loading ? (
                <Badge variant="running">
                  Streaming
                </Badge>
              ) : (
                <Badge variant="outline">
                  Idle
                </Badge>
              )}

              {onClearThread ? (
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={onClearThread}
                >
                  Clear Thread
                </Button>
              ) : null}
            </div>
          </div>

          <div
            className={cn(
              "grid grid-cols-1 gap-4",
              "lg:grid-cols-4"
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
                Thread ID
              </div>

              <div
                className={cn(
                  "mt-2 truncate font-mono text-sm"
                )}
              >
                {threadId}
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
                <MessageSquare className="h-3.5 w-3.5" />

                Messages
              </div>

              <div
                className={cn(
                  "mt-2 text-2xl font-semibold"
                )}
              >
                {messages.length}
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

                Governance
              </div>

              <div
                className={cn(
                  "mt-2 text-sm font-semibold text-audit-success"
                )}
              >
                Policy Active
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
                <Sparkles className="h-3.5 w-3.5" />

                Runtime
              </div>

              <div
                className={cn(
                  "mt-2 text-sm font-semibold"
                )}
              >
                Deterministic
              </div>
            </div>
          </div>

          {escalationAware &&
          escalationCount > 0 ? (
            <div
              className={cn(
                "flex items-start gap-4 rounded-2xl",
                "border border-audit-danger/30",
                "bg-audit-danger/10 p-5"
              )}
            >
              <ShieldAlert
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
                  Governance Escalations Detected
                </h3>

                <p
                  className={cn(
                    "text-sm leading-7 text-muted-foreground"
                  )}
                >
                  One or more orchestration
                  responses triggered escalation
                  workflows requiring operational
                  review, compliance validation,
                  or manual approval before
                  execution continuation.
                </p>
              </div>
            </div>
          ) : null}
        </div>
      </div>

      <div
        ref={scrollReference}
        className={cn(
          "max-h-[1000px] space-y-6 overflow-y-auto",
          "bg-background/20 px-6 py-6"
        )}
      >
        {messages.length === 0 ? (
          <div
            className={cn(
              "flex min-h-[420px] flex-col items-center justify-center",
              "gap-6 text-center"
            )}
          >
            <div
              className={cn(
                "flex h-24 w-24 items-center justify-center rounded-3xl",
                "border border-primary/20 bg-primary/10"
              )}
            >
              <Bot
                className={cn(
                  "h-12 w-12 text-primary"
                )}
              />
            </div>

            <div
              className={cn(
                "space-y-3"
              )}
            >
              <h3
                className={cn(
                  "text-2xl font-semibold tracking-tight"
                )}
              >
                Start orchestration conversation
              </h3>

              <p
                className={cn(
                  "max-w-2xl text-sm leading-7 text-muted-foreground"
                )}
              >
                Coordinate deterministic
                execution workflows across CEO,
                CTO, Engineer, Security,
                DevOps, and Reviewer agents with
                governance-aware orchestration,
                audit preservation, and
                escalation-safe execution.
              </p>
            </div>

            <div
              className={cn(
                "flex flex-wrap items-center justify-center gap-2"
              )}
            >
              <Badge variant="success">
                Audit Logging
              </Badge>

              <Badge variant="terminal">
                Replay Compatible
              </Badge>

              <Badge variant="outline">
                Policy Enforcement
              </Badge>

              <Badge variant="warning">
                Escalation Ready
              </Badge>
            </div>
          </div>
        ) : (
          messages.map((message) => {
            return (
              <ChatMessage
                key={message.id}
                {...message}
              />
            );
          })
        )}
      </div>

      <div
        className={cn(
          "border-t border-border bg-background/30 p-6"
        )}
      >
        <ChatInput
          value={input}
          onChange={onInputChange}
          onSubmit={onSubmit}
          onStop={onStop}
          loading={loading}
          deterministicMode={
            deterministicMode
          }
          governanceEnabled={
            governanceEnabled
          }
          escalationAware={
            escalationAware
          }
          attachments={attachments}
          onAttach={onAttach}
          onRemoveAttachment={
            onRemoveAttachment
          }
        />
      </div>
    </div>
  );
}

export default AgentChatThread;