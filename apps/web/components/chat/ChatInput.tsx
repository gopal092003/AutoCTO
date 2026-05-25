"use client";

import * as React from "react";

import {
  AlertTriangle,
  Paperclip,
  Send,
  ShieldAlert,
  Sparkles,
  StopCircle
} from "lucide-react";

import { cn } from "@/lib/utils";

import { Button } from "@/components/common/Button";

import { Badge } from "@/components/common/Badge";

export interface ChatInputAttachment {
  readonly id: string;

  readonly name: string;

  readonly size?: string;

  readonly type?: string;
}

export interface ChatInputProperties {
  readonly value: string;

  readonly onChange: (
    value: string
  ) => void;

  readonly onSubmit: () => void;

  readonly onStop?: () => void;

  readonly placeholder?: string;

  readonly disabled?: boolean;

  readonly loading?: boolean;

  readonly deterministicMode?: boolean;

  readonly governanceEnabled?: boolean;

  readonly escalationAware?: boolean;

  readonly attachments?: ChatInputAttachment[];

  readonly maxLength?: number;

  readonly className?: string;

  readonly onAttach?: () => void;

  readonly onRemoveAttachment?: (
    attachmentId: string
  ) => void;
}

export function ChatInput({
  value,
  onChange,
  onSubmit,
  onStop,
  placeholder = "Send a deterministic orchestration instruction...",
  disabled = false,
  loading = false,
  deterministicMode = true,
  governanceEnabled = true,
  escalationAware = true,
  attachments = [],
  maxLength = 12000,
  className,
  onAttach,
  onRemoveAttachment
}: ChatInputProperties): React.ReactElement {
  const textareaReference =
    React.useRef<HTMLTextAreaElement | null>(
      null
    );

  const characterCount =
    value.length;

  const nearLimit =
    characterCount >
    maxLength * 0.8;

  React.useEffect(() => {
    const textarea =
      textareaReference.current;

    if (!textarea) {
      return;
    }

    textarea.style.height = "0px";

    textarea.style.height = `${Math.min(
      textarea.scrollHeight,
      320
    )}px`;
  }, [value]);

  const handleSubmit =
    (): void => {
      if (
        disabled ||
        loading ||
        value.trim().length === 0
      ) {
        return;
      }

      onSubmit();
    };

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
          "border-b border-border px-5 py-4"
        )}
      >
        <div
          className={cn(
            "flex flex-col gap-4",
            "lg:flex-row lg:items-center lg:justify-between"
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
              <h3
                className={cn(
                  "text-lg font-semibold tracking-tight"
                )}
              >
                Agent Command Input
              </h3>

              {deterministicMode ? (
                <Badge variant="terminal">
                  Deterministic
                </Badge>
              ) : null}

              {governanceEnabled ? (
                <Badge variant="success">
                  Governance Enabled
                </Badge>
              ) : null}

              {escalationAware ? (
                <Badge variant="warning">
                  Escalation Aware
                </Badge>
              ) : null}
            </div>

            <p
              className={cn(
                "text-sm text-muted-foreground"
              )}
            >
              Structured orchestration messaging
              with audit preservation, policy-aware
              execution, and operational safety
              controls.
            </p>
          </div>

          <div
            className={cn(
              "flex flex-wrap items-center gap-2"
            )}
          >
            <Badge
              variant={
                nearLimit
                  ? "warning"
                  : "outline"
              }
            >
              {characterCount}/{maxLength}
            </Badge>

            {loading ? (
              <Badge variant="running">
                Streaming Response
              </Badge>
            ) : (
              <Badge variant="secondary">
                Idle
              </Badge>
            )}
          </div>
        </div>
      </div>

      <div
        className={cn(
          "space-y-5 p-5"
        )}
      >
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
              Attached Artifacts
            </div>

            <div
              className={cn(
                "flex flex-wrap gap-2"
              )}
            >
              {attachments.map(
                (attachment) => {
                  return (
                    <div
                      key={attachment.id}
                      className={cn(
                        "flex items-center gap-3 rounded-xl border",
                        "border-border bg-background/50 px-4 py-3"
                      )}
                    >
                      <Paperclip
                        className={cn(
                          "h-4 w-4 text-primary"
                        )}
                      />

                      <div
                        className={cn(
                          "min-w-0"
                        )}
                      >
                        <div
                          className={cn(
                            "truncate text-sm font-medium"
                          )}
                        >
                          {
                            attachment.name
                          }
                        </div>

                        <div
                          className={cn(
                            "text-xs text-muted-foreground"
                          )}
                        >
                          {attachment.type ??
                            "artifact"}

                          {attachment.size
                            ? ` • ${attachment.size}`
                            : ""}
                        </div>
                      </div>

                      {onRemoveAttachment ? (
                        <button
                          type="button"
                          onClick={() => {
                            onRemoveAttachment(
                              attachment.id
                            );
                          }}
                          className={cn(
                            "rounded-md border border-border px-2 py-1",
                            "text-xs transition-colors hover:border-primary/40"
                          )}
                        >
                          Remove
                        </button>
                      ) : null}
                    </div>
                  );
                }
              )}
            </div>
          </div>
        ) : null}

        <div
          className={cn(
            "relative"
          )}
        >
          <textarea
            ref={textareaReference}
            value={value}
            disabled={disabled}
            placeholder={placeholder}
            maxLength={maxLength}
            onChange={(event) => {
              onChange(
                event.target.value
              );
            }}
            onKeyDown={(event) => {
              if (
                event.key === "Enter" &&
                !event.shiftKey
              ) {
                event.preventDefault();

                handleSubmit();
              }
            }}
            className={cn(
              "min-h-[160px] w-full resize-none rounded-2xl border",
              "border-border bg-background/50 px-5 py-4",
              "text-sm leading-7 outline-none transition-all",
              "placeholder:text-muted-foreground",
              "focus:border-primary focus:ring-2 focus:ring-primary/20",
              "disabled:cursor-not-allowed disabled:opacity-60"
            )}
          />

          <div
            className={cn(
              "pointer-events-none absolute bottom-4 right-4"
            )}
          >
            <Sparkles
              className={cn(
                "h-5 w-5 text-primary/50"
              )}
            />
          </div>
        </div>

        <div
          className={cn(
            "flex flex-col gap-5",
            "xl:flex-row xl:items-end xl:justify-between"
          )}
        >
          <div
            className={cn(
              "space-y-4"
            )}
          >
            <div
              className={cn(
                "flex flex-wrap items-center gap-2"
              )}
            >
              <Badge variant="outline">
                Policy Validation
              </Badge>

              <Badge variant="success">
                Audit Logging
              </Badge>

              <Badge variant="terminal">
                Traceability
              </Badge>

              <Badge variant="secondary">
                Replay Compatible
              </Badge>
            </div>

            <div
              className={cn(
                "flex items-start gap-3 rounded-xl",
                "border border-primary/20 bg-primary/5 p-4"
              )}
            >
              <ShieldAlert
                className={cn(
                  "mt-0.5 h-5 w-5 shrink-0 text-primary"
                )}
              />

              <div
                className={cn(
                  "space-y-1"
                )}
              >
                <div
                  className={cn(
                    "text-sm font-semibold"
                  )}
                >
                  Governance-Aware Execution
                </div>

                <div
                  className={cn(
                    "max-w-3xl text-sm leading-7 text-muted-foreground"
                  )}
                >
                  Commands are processed under
                  deterministic orchestration,
                  escalation-aware governance,
                  audit evidence preservation,
                  and operational safety policies.
                </div>
              </div>
            </div>

            {nearLimit ? (
              <div
                className={cn(
                  "flex items-start gap-3 rounded-xl",
                  "border border-audit-warning/30",
                  "bg-audit-warning/10 p-4"
                )}
              >
                <AlertTriangle
                  className={cn(
                    "mt-0.5 h-5 w-5 shrink-0 text-audit-warning"
                  )}
                />

                <div
                  className={cn(
                    "text-sm text-muted-foreground"
                  )}
                >
                  Input is approaching the
                  configured orchestration
                  message limit.
                </div>
              </div>
            ) : null}
          </div>

          <div
            className={cn(
              "flex flex-wrap items-center gap-3"
            )}
          >
            {onAttach ? (
              <Button
                variant="outline"
                onClick={onAttach}
                leftIcon={
                  <Paperclip className="h-4 w-4" />
                }
              >
                Attach Artifact
              </Button>
            ) : null}

            {loading && onStop ? (
              <Button
                variant="destructive"
                onClick={onStop}
                leftIcon={
                  <StopCircle className="h-4 w-4" />
                }
              >
                Stop Execution
              </Button>
            ) : null}

            <Button
              onClick={handleSubmit}
              disabled={
                disabled ||
                loading ||
                value.trim().length === 0
              }
              leftIcon={
                <Send className="h-4 w-4" />
              }
            >
              Send Command
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default ChatInput;