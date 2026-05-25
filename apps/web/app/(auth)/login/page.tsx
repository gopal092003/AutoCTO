"use client";

import * as React from "react";

import Link from "next/link";

import {
  signIn
} from "next-auth/react";

import {
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  Loader2,
  LockKeyhole,
  ShieldCheck
} from "lucide-react";

import {
  cn
} from "@/lib/utils";

import {
  Badge
} from "@/components/common/Badge";

import {
  Button
} from "@/components/common/Button";

interface LoginFormState {
  readonly email: string;

  readonly password: string;
}

const SECURITY_CONTROLS = [
  "Deterministic authentication enforcement",

  "Governance-aware access validation",

  "Audit-safe session traceability",

  "Role-based operational isolation"
];

export default function LoginPage():
  React.ReactElement {
  const [
    formState,
    setFormState
  ] = React.useState<LoginFormState>(
    {
      email: "",

      password: ""
    }
  );

  const [
    isSubmitting,
    setIsSubmitting
  ] = React.useState<boolean>(
    false
  );

  const [
    errorMessage,
    setErrorMessage
  ] = React.useState<
    string | null
  >(null);

  const handleInputChange =
    React.useCallback(
      (
        event: React.ChangeEvent<HTMLInputElement>
      ): void => {
        const {
          name,
          value
        } = event.target;

        setFormState(
          (
            previousState
          ) => {
            return {
              ...previousState,

              [name]:
                value
            };
          }
        );
      },
      []
    );

  const handleSubmit =
    React.useCallback(
      async (
        event: React.FormEvent<HTMLFormElement>
      ): Promise<void> => {
        event.preventDefault();

        setIsSubmitting(
          true
        );

        setErrorMessage(
          null
        );

        try {
          const response =
            await signIn(
              "credentials",
              {
                email:
                  formState.email,

                password:
                  formState.password,

                redirect: false,

                callbackUrl:
                  "/projects"
              }
            );

          if (
            response?.error
          ) {
            setErrorMessage(
              "Authentication failed. Governance validation rejected the supplied credentials."
            );

            return;
          }

          window.location.href =
            response?.url ??
            "/projects";
        } catch (
          error
        ) {
          console.error(
            "[AutoCTO][Login]",
            error
          );

          setErrorMessage(
            "Unexpected authentication failure occurred during deterministic session initialization."
          );
        } finally {
          setIsSubmitting(
            false
          );
        }
      },
      [formState]
    );

  return (
    <div
      className={cn(
        "relative flex min-h-screen overflow-hidden"
      )}
    >
      <div
        className={cn(
          "absolute inset-0"
        )}
      >
        <div
          className={cn(
            "absolute inset-0 bg-[radial-gradient(circle_at_top,rgba(59,130,246,0.14),transparent_45%)]"
          )}
        />

        <div
          className={cn(
            "absolute left-0 top-0 h-[600px] w-[600px] rounded-full bg-primary/10 blur-3xl"
          )}
        />

        <div
          className={cn(
            "absolute bottom-0 right-0 h-[500px] w-[500px] rounded-full bg-cyan-500/10 blur-3xl"
          )}
        />
      </div>

      <div
        className={cn(
          "relative z-10 grid min-h-screen w-full grid-cols-1 xl:grid-cols-[1fr_520px]"
        )}
      >
        <div
          className={cn(
            "hidden border-r border-border/60 xl:flex"
          )}
        >
          <div
            className={cn(
              "flex w-full flex-col justify-between px-16 py-14"
            )}
          >
            <div
              className={cn(
                "space-y-10"
              )}
            >
              <div
                className={cn(
                  "flex items-center gap-5"
                )}
              >
                <div
                  className={cn(
                    "flex h-16 w-16 items-center justify-center rounded-[28px] border border-primary/20 bg-primary/10"
                  )}
                >
                  <ShieldCheck
                    className={cn(
                      "h-8 w-8 text-primary"
                    )}
                  />
                </div>

                <div>
                  <div
                    className={cn(
                      "text-sm font-semibold uppercase tracking-[0.3em] text-primary"
                    )}
                  >
                    AutoCTO
                  </div>

                  <div
                    className={cn(
                      "mt-2 text-4xl font-black tracking-tight"
                    )}
                  >
                    Governance-first
                    autonomous SDLC
                    orchestration.
                  </div>
                </div>
              </div>

              <div
                className={cn(
                  "space-y-6"
                )}
              >
                <div
                  className={cn(
                    "flex flex-wrap items-center gap-3"
                  )}
                >
                  <Badge variant="success">
                    Governance Active
                  </Badge>

                  <Badge variant="outline">
                    Deterministic Runtime
                  </Badge>

                  <Badge variant="terminal">
                    Audit Safe
                  </Badge>
                </div>

                <p
                  className={cn(
                    "max-w-2xl text-lg leading-9 text-muted-foreground"
                  )}
                >
                  AutoCTO coordinates
                  enterprise AI agents
                  through deterministic
                  orchestration,
                  policy validation,
                  audit preservation,
                  security-first
                  governance, rollback
                  compatibility, and
                  operational resilience.
                </p>
              </div>

              <div
                className={cn(
                  "grid grid-cols-1 gap-5"
                )}
              >
                {SECURITY_CONTROLS.map(
                  (
                    control
                  ) => {
                    return (
                      <div
                        key={
                          control
                        }
                        className={cn(
                          "flex items-start gap-4 rounded-3xl border border-border bg-card/50 p-5 backdrop-blur-sm"
                        )}
                      >
                        <div
                          className={cn(
                            "mt-1 flex h-10 w-10 shrink-0 items-center justify-center rounded-2xl border border-emerald-500/20 bg-emerald-500/10"
                          )}
                        >
                          <CheckCircle2
                            className={cn(
                              "h-5 w-5 text-emerald-400"
                            )}
                          />
                        </div>

                        <div
                          className={cn(
                            "text-sm font-medium leading-8"
                          )}
                        >
                          {control}
                        </div>
                      </div>
                    );
                  }
                )}
              </div>
            </div>

            <div
              className={cn(
                "rounded-3xl border border-primary/20 bg-primary/5 p-6"
              )}
            >
              <div
                className={cn(
                  "flex items-start gap-4"
                )}
              >
                <div
                  className={cn(
                    "flex h-12 w-12 items-center justify-center rounded-2xl border border-primary/20 bg-primary/10"
                  )}
                >
                  <LockKeyhole
                    className={cn(
                      "h-6 w-6 text-primary"
                    )}
                  />
                </div>

                <div
                  className={cn(
                    "space-y-2"
                  )}
                >
                  <div
                    className={cn(
                      "font-semibold"
                    )}
                  >
                    Enterprise access control
                  </div>

                  <p
                    className={cn(
                      "text-sm leading-8 text-muted-foreground"
                    )}
                  >
                    Authentication events
                    are preserved for audit
                    evidence generation,
                    escalation review,
                    operational governance,
                    and compliance
                    validation workflows.
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div
          className={cn(
            "flex items-center justify-center px-6 py-12"
          )}
        >
          <div
            className={cn(
              "w-full max-w-md rounded-[36px] border border-border bg-card/80 p-8 shadow-2xl backdrop-blur-xl sm:p-10"
            )}
          >
            <div
              className={cn(
                "space-y-8"
              )}
            >
              <div
                className={cn(
                  "space-y-4"
                )}
              >
                <div
                  className={cn(
                    "flex items-center gap-3"
                  )}
                >
                  <Badge variant="outline">
                    Secure Login
                  </Badge>

                  <Badge variant="success">
                    Access Validation
                  </Badge>
                </div>

                <div
                  className={cn(
                    "space-y-3"
                  )}
                >
                  <h1
                    className={cn(
                      "text-4xl font-black tracking-tight"
                    )}
                  >
                    Authenticate into
                    AutoCTO.
                  </h1>

                  <p
                    className={cn(
                      "text-sm leading-8 text-muted-foreground"
                    )}
                  >
                    Access deterministic
                    orchestration
                    workflows, governance
                    dashboards, audit
                    timelines, deployment
                    systems, and
                    operational execution
                    tooling.
                  </p>
                </div>
              </div>

              {errorMessage ? (
                <div
                  className={cn(
                    "flex items-start gap-4 rounded-3xl border border-destructive/20 bg-destructive/10 p-5"
                  )}
                >
                  <div
                    className={cn(
                      "flex h-10 w-10 shrink-0 items-center justify-center rounded-2xl border border-destructive/20 bg-destructive/10"
                    )}
                  >
                    <AlertTriangle
                      className={cn(
                        "h-5 w-5 text-destructive"
                      )}
                    />
                  </div>

                  <div
                    className={cn(
                      "space-y-1"
                    )}
                  >
                    <div
                      className={cn(
                        "font-semibold text-destructive"
                      )}
                    >
                      Authentication rejected
                    </div>

                    <p
                      className={cn(
                        "text-sm leading-7 text-destructive/90"
                      )}
                    >
                      {errorMessage}
                    </p>
                  </div>
                </div>
              ) : null}

              <form
                onSubmit={
                  handleSubmit
                }
                className={cn(
                  "space-y-6"
                )}
              >
                <div
                  className={cn(
                    "space-y-2"
                  )}
                >
                  <label
                    htmlFor="email"
                    className={cn(
                      "text-sm font-semibold"
                    )}
                  >
                    Enterprise Email
                  </label>

                  <input
                    id="email"
                    name="email"
                    type="email"
                    autoComplete="email"
                    required
                    value={
                      formState.email
                    }
                    onChange={
                      handleInputChange
                    }
                    placeholder="operator@autocto.dev"
                    className={cn(
                      "flex h-14 w-full rounded-2xl border border-border bg-background/70 px-5 text-sm outline-none transition-all duration-200",
                      "placeholder:text-muted-foreground",
                      "focus:border-primary/40 focus:ring-2 focus:ring-primary/20"
                    )}
                  />
                </div>

                <div
                  className={cn(
                    "space-y-2"
                  )}
                >
                  <div
                    className={cn(
                      "flex items-center justify-between"
                    )}
                  >
                    <label
                      htmlFor="password"
                      className={cn(
                        "text-sm font-semibold"
                      )}
                    >
                      Password
                    </label>

                    <Link
                      href="/support"
                      className={cn(
                        "text-xs font-medium text-primary transition-colors hover:text-primary/80"
                      )}
                    >
                      Escalate Access Issue
                    </Link>
                  </div>

                  <input
                    id="password"
                    name="password"
                    type="password"
                    autoComplete="current-password"
                    required
                    value={
                      formState.password
                    }
                    onChange={
                      handleInputChange
                    }
                    placeholder="••••••••••••"
                    className={cn(
                      "flex h-14 w-full rounded-2xl border border-border bg-background/70 px-5 text-sm outline-none transition-all duration-200",
                      "placeholder:text-muted-foreground",
                      "focus:border-primary/40 focus:ring-2 focus:ring-primary/20"
                    )}
                  />
                </div>

                <Button
                  type="submit"
                  size="lg"
                  disabled={
                    isSubmitting
                  }
                  className={cn(
                    "w-full"
                  )}
                  rightIcon={
                    isSubmitting ? (
                      <Loader2
                        className="h-5 w-5 animate-spin"
                      />
                    ) : (
                      <ArrowRight className="h-5 w-5" />
                    )
                  }
                >
                  {isSubmitting
                    ? "Initializing Session"
                    : "Authenticate"}
                </Button>
              </form>

              <div
                className={cn(
                  "rounded-3xl border border-border bg-background/60 p-5"
                )}
              >
                <div
                  className={cn(
                    "mb-4 flex items-center gap-3"
                  )}
                >
                  <div
                    className={cn(
                      "h-2.5 w-2.5 rounded-full bg-emerald-400"
                    )}
                  />

                  <div
                    className={cn(
                      "text-sm font-semibold"
                    )}
                  >
                    Runtime governance controls
                  </div>
                </div>

                <div
                  className={cn(
                    "space-y-3"
                  )}
                >
                  {[
                    "Session audit logging enabled",
                    "Deterministic access validation active",
                    "Policy enforcement synchronized"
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
                            "text-sm text-muted-foreground"
                          )}
                        >
                          • {item}
                        </div>
                      );
                    }
                  )}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}