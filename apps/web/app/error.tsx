"use client";

import * as React from "react";

import {
  AlertTriangle,
  ArrowLeft,
  RefreshCcw,
  ShieldAlert
} from "lucide-react";

import {
  cn
} from "@/lib/utils";

import {
  Button
} from "@/components/common/Button";

export interface GlobalErrorProperties {
  readonly error: Error & {
    digest?: string;
  };

  readonly reset: () => void;
}

export default function GlobalError({
  error,
  reset
}: GlobalErrorProperties): React.ReactElement {
  React.useEffect(() => {
    console.error(
      "[AutoCTO][WebApp][GlobalError]",
      error
    );
  }, [error]);

  return (
    <html lang="en">
      <body
        className={cn(
          "min-h-screen bg-background text-foreground antialiased"
        )}
      >
        <div
          className={cn(
            "relative flex min-h-screen items-center justify-center overflow-hidden px-6 py-16"
          )}
        >
          <div
            className={cn(
              "absolute inset-0"
            )}
          >
            <div
              className={cn(
                "absolute inset-0 bg-[radial-gradient(circle_at_top,rgba(239,68,68,0.12),transparent_45%)]"
              )}
            />

            <div
              className={cn(
                "absolute left-1/2 top-1/2 h-[600px] w-[600px] -translate-x-1/2 -translate-y-1/2 rounded-full bg-destructive/10 blur-3xl"
              )}
            />
          </div>

          <div
            className={cn(
              "relative z-10 flex w-full max-w-3xl flex-col gap-8 rounded-[36px] border border-border bg-card/80 p-10 shadow-2xl backdrop-blur-xl"
            )}
          >
            <div
              className={cn(
                "flex flex-col gap-6 sm:flex-row sm:items-start sm:justify-between"
              )}
            >
              <div
                className={cn(
                  "flex items-start gap-5"
                )}
              >
                <div
                  className={cn(
                    "flex h-16 w-16 shrink-0 items-center justify-center rounded-3xl border border-destructive/20 bg-destructive/10"
                  )}
                >
                  <ShieldAlert
                    className={cn(
                      "h-8 w-8 text-destructive"
                    )}
                  />
                </div>

                <div
                  className={cn(
                    "space-y-4"
                  )}
                >
                  <div
                    className={cn(
                      "space-y-2"
                    )}
                  >
                    <div
                      className={cn(
                        "inline-flex items-center gap-2 rounded-full border border-destructive/20 bg-destructive/10 px-3 py-1.5"
                      )}
                    >
                      <AlertTriangle
                        className={cn(
                          "h-4 w-4 text-destructive"
                        )}
                      />

                      <span
                        className={cn(
                          "text-xs font-semibold uppercase tracking-[0.2em] text-destructive"
                        )}
                      >
                        Runtime Escalation
                      </span>
                    </div>

                    <h1
                      className={cn(
                        "text-4xl font-black tracking-tight sm:text-5xl"
                      )}
                    >
                      Critical application
                      failure detected.
                    </h1>
                  </div>

                  <p
                    className={cn(
                      "max-w-2xl text-sm leading-8 text-muted-foreground sm:text-base"
                    )}
                  >
                    AutoCTO encountered an
                    unrecoverable runtime exception
                    during deterministic orchestration
                    execution. Governance safeguards
                    halted workflow continuation to
                    preserve audit integrity,
                    rollback compatibility, and
                    operational safety.
                  </p>
                </div>
              </div>
            </div>

            <div
              className={cn(
                "grid grid-cols-1 gap-5 xl:grid-cols-2"
              )}
            >
              <div
                className={cn(
                  "rounded-3xl border border-border bg-background/60 p-6"
                )}
              >
                <div
                  className={cn(
                    "mb-5 flex items-center gap-3"
                  )}
                >
                  <div
                    className={cn(
                      "flex h-10 w-10 items-center justify-center rounded-2xl border border-primary/20 bg-primary/10"
                    )}
                  >
                    <ShieldAlert
                      className={cn(
                        "h-5 w-5 text-primary"
                      )}
                    />
                  </div>

                  <div>
                    <div
                      className={cn(
                        "font-semibold"
                      )}
                    >
                      Governance Response
                    </div>

                    <div
                      className={cn(
                        "text-xs text-muted-foreground"
                      )}
                    >
                      Automatic containment engaged
                    </div>
                  </div>
                </div>

                <div
                  className={cn(
                    "space-y-4"
                  )}
                >
                  {[
                    "Execution pipeline halted safely",
                    "Rollback compatibility preserved",
                    "Audit evidence retained",
                    "Escalation workflow activated"
                  ].map(
                    (
                      item
                    ) => {
                      return (
                        <div
                          key={
                            item
                          }
                          className={cn(
                            "flex items-center gap-3 rounded-2xl border border-border bg-card/60 px-4 py-3"
                          )}
                        >
                          <div
                            className={cn(
                              "h-2.5 w-2.5 rounded-full bg-primary"
                            )}
                          />

                          <span
                            className={cn(
                              "text-sm font-medium"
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

              <div
                className={cn(
                  "rounded-3xl border border-border bg-background/60 p-6"
                )}
              >
                <div
                  className={cn(
                    "mb-5 flex items-center gap-3"
                  )}
                >
                  <div
                    className={cn(
                      "flex h-10 w-10 items-center justify-center rounded-2xl border border-amber-500/20 bg-amber-500/10"
                    )}
                  >
                    <AlertTriangle
                      className={cn(
                        "h-5 w-5 text-amber-400"
                      )}
                    />
                  </div>

                  <div>
                    <div
                      className={cn(
                        "font-semibold"
                      )}
                    >
                      Failure Diagnostics
                    </div>

                    <div
                      className={cn(
                        "text-xs text-muted-foreground"
                      )}
                    >
                      Structured runtime metadata
                    </div>
                  </div>
                </div>

                <div
                  className={cn(
                    "space-y-4"
                  )}
                >
                  <div
                    className={cn(
                      "rounded-2xl border border-border bg-card/60 p-4"
                    )}
                  >
                    <div
                      className={cn(
                        "mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-muted-foreground"
                      )}
                    >
                      Error Message
                    </div>

                    <div
                      className={cn(
                        "break-words font-mono text-sm leading-7 text-foreground"
                      )}
                    >
                      {error.message ||
                        "Unknown runtime exception"}
                    </div>
                  </div>

                  <div
                    className={cn(
                      "rounded-2xl border border-border bg-card/60 p-4"
                    )}
                  >
                    <div
                      className={cn(
                        "mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-muted-foreground"
                      )}
                    >
                      Audit Digest
                    </div>

                    <div
                      className={cn(
                        "font-mono text-sm text-muted-foreground"
                      )}
                    >
                      {error.digest ??
                        "No digest available"}
                    </div>
                  </div>

                  <div
                    className={cn(
                      "rounded-2xl border border-border bg-card/60 p-4"
                    )}
                  >
                    <div
                      className={cn(
                        "mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-muted-foreground"
                      )}
                    >
                      Escalation Status
                    </div>

                    <div
                      className={cn(
                        "inline-flex items-center rounded-full border border-destructive/20 bg-destructive/10 px-3 py-1 text-xs font-semibold text-destructive"
                      )}
                    >
                      CHANGES_REQUIRED
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div
              className={cn(
                "flex flex-col gap-4 border-t border-border pt-8 sm:flex-row sm:items-center sm:justify-between"
              )}
            >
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
                  Deterministic recovery controls
                  available
                </div>

                <div
                  className={cn(
                    "text-sm text-muted-foreground"
                  )}
                >
                  Review operational logs, validate
                  governance state, and retry
                  execution after remediation.
                </div>
              </div>

              <div
                className={cn(
                  "flex flex-wrap items-center gap-3"
                )}
              >
                <Button
                  variant="outline"
                  leftIcon={
                    <ArrowLeft className="h-4 w-4" />
                  }
                  onClick={(): void => {
                    window.location.href =
                      "/";
                  }}
                >
                  Return Home
                </Button>

                <Button
                  leftIcon={
                    <RefreshCcw className="h-4 w-4" />
                  }
                  onClick={(): void => {
                    reset();
                  }}
                >
                  Retry Execution
                </Button>
              </div>
            </div>
          </div>
        </div>
      </body>
    </html>
  );
}