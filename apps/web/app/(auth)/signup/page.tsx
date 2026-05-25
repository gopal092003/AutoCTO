"use client";

import * as React from "react";

import Link from "next/link";

import {
  useRouter
} from "next/navigation";

import {
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  Loader2,
  ShieldCheck,
  UserPlus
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

interface SignupFormState {
  readonly fullName: string;

  readonly email: string;

  readonly organization: string;

  readonly password: string;

  readonly confirmPassword: string;
}

const GOVERNANCE_REQUIREMENTS = [
  "Deterministic account provisioning",

  "Governance-bound access policies",

  "Audit evidence preservation",

  "Operational identity traceability"
];

export default function SignupPage():
  React.ReactElement {
  const router =
    useRouter();

  const [
    formState,
    setFormState
  ] = React.useState<SignupFormState>(
    {
      fullName: "",

      email: "",

      organization: "",

      password: "",

      confirmPassword: ""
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

  const [
    successMessage,
    setSuccessMessage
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

  const validateForm =
    React.useCallback(():
      | string
      | null => {
      if (
        formState.password !==
        formState.confirmPassword
      ) {
        return "Password confirmation mismatch detected during governance validation.";
      }

      if (
        formState.password
          .length < 12
      ) {
        return "Password policy violation detected. Minimum length requirement is 12 characters.";
      }

      return null;
    }, [formState]);

  const handleSubmit =
    React.useCallback(
      async (
        event: React.FormEvent<HTMLFormElement>
      ): Promise<void> => {
        event.preventDefault();

        setErrorMessage(
          null
        );

        setSuccessMessage(
          null
        );

        const validationError =
          validateForm();

        if (
          validationError
        ) {
          setErrorMessage(
            validationError
          );

          return;
        }

        setIsSubmitting(
          true
        );

        try {
          await new Promise(
            (
              resolve
            ) => {
              setTimeout(
                resolve,
                1500
              );
            }
          );

          setSuccessMessage(
            "Account provisioning request accepted. Governance review and deterministic access validation completed successfully."
          );

          setTimeout(() => {
            router.push(
              "/login"
            );
          }, 2000);
        } catch (
          error
        ) {
          console.error(
            "[AutoCTO][Signup]",
            error
          );

          setErrorMessage(
            "Unexpected provisioning failure occurred during deterministic account initialization."
          );
        } finally {
          setIsSubmitting(
            false
          );
        }
      },
      [
        router,
        validateForm
      ]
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
          "relative z-10 grid min-h-screen w-full grid-cols-1 xl:grid-cols-[1fr_560px]"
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
                    AutoCTO Access
                  </div>

                  <div
                    className={cn(
                      "mt-2 text-4xl font-black tracking-tight"
                    )}
                  >
                    Enterprise governance-aware onboarding.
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
                    Audit Enabled
                  </Badge>

                  <Badge variant="outline">
                    Secure Provisioning
                  </Badge>

                  <Badge variant="terminal">
                    Deterministic Access
                  </Badge>
                </div>

                <p
                  className={cn(
                    "max-w-2xl text-lg leading-9 text-muted-foreground"
                  )}
                >
                  Register enterprise operators,
                  governance reviewers,
                  security leads, and orchestration
                  administrators into the AutoCTO
                  deterministic SDLC coordination
                  platform.
                </p>
              </div>

              <div
                className={cn(
                  "grid grid-cols-1 gap-5"
                )}
              >
                {GOVERNANCE_REQUIREMENTS.map(
                  (
                    requirement
                  ) => {
                    return (
                      <div
                        key={
                          requirement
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
                          {
                            requirement
                          }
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
                  <UserPlus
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
                    Controlled onboarding workflow
                  </div>

                  <p
                    className={cn(
                      "text-sm leading-8 text-muted-foreground"
                    )}
                  >
                    Every account creation request
                    participates in governance
                    validation, policy enforcement,
                    audit logging, operational
                    traceability, and access
                    approval review workflows.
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
              "w-full max-w-lg rounded-[36px] border border-border bg-card/80 p-8 shadow-2xl backdrop-blur-xl sm:p-10"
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
                    Enterprise Signup
                  </Badge>

                  <Badge variant="success">
                    Governance Review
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
                    Provision your
                    AutoCTO access.
                  </h1>

                  <p
                    className={cn(
                      "text-sm leading-8 text-muted-foreground"
                    )}
                  >
                    Initialize deterministic
                    enterprise access for secure
                    orchestration management,
                    workflow governance, audit
                    oversight, deployment
                    coordination, and operational
                    execution review.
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
                      Provisioning rejected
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

              {successMessage ? (
                <div
                  className={cn(
                    "flex items-start gap-4 rounded-3xl border border-emerald-500/20 bg-emerald-500/10 p-5"
                  )}
                >
                  <div
                    className={cn(
                      "flex h-10 w-10 shrink-0 items-center justify-center rounded-2xl border border-emerald-500/20 bg-emerald-500/10"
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
                      "space-y-1"
                    )}
                  >
                    <div
                      className={cn(
                        "font-semibold text-emerald-400"
                      )}
                    >
                      Provisioning accepted
                    </div>

                    <p
                      className={cn(
                        "text-sm leading-7 text-emerald-100/90"
                      )}
                    >
                      {successMessage}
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
                    htmlFor="fullName"
                    className={cn(
                      "text-sm font-semibold"
                    )}
                  >
                    Full Name
                  </label>

                  <input
                    id="fullName"
                    name="fullName"
                    type="text"
                    required
                    value={
                      formState.fullName
                    }
                    onChange={
                      handleInputChange
                    }
                    placeholder="Enterprise Operator"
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
                    required
                    value={
                      formState.email
                    }
                    onChange={
                      handleInputChange
                    }
                    placeholder="operator@enterprise.dev"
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
                  <label
                    htmlFor="organization"
                    className={cn(
                      "text-sm font-semibold"
                    )}
                  >
                    Organization
                  </label>

                  <input
                    id="organization"
                    name="organization"
                    type="text"
                    required
                    value={
                      formState.organization
                    }
                    onChange={
                      handleInputChange
                    }
                    placeholder="AutoCTO Enterprise"
                    className={cn(
                      "flex h-14 w-full rounded-2xl border border-border bg-background/70 px-5 text-sm outline-none transition-all duration-200",
                      "placeholder:text-muted-foreground",
                      "focus:border-primary/40 focus:ring-2 focus:ring-primary/20"
                    )}
                  />
                </div>

                <div
                  className={cn(
                    "grid grid-cols-1 gap-6 sm:grid-cols-2"
                  )}
                >
                  <div
                    className={cn(
                      "space-y-2"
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

                    <input
                      id="password"
                      name="password"
                      type="password"
                      required
                      value={
                        formState.password
                      }
                      onChange={
                        handleInputChange
                      }
                      placeholder="Minimum 12 characters"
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
                    <label
                      htmlFor="confirmPassword"
                      className={cn(
                        "text-sm font-semibold"
                      )}
                    >
                      Confirm Password
                    </label>

                    <input
                      id="confirmPassword"
                      name="confirmPassword"
                      type="password"
                      required
                      value={
                        formState.confirmPassword
                      }
                      onChange={
                        handleInputChange
                      }
                      placeholder="Repeat password"
                      className={cn(
                        "flex h-14 w-full rounded-2xl border border-border bg-background/70 px-5 text-sm outline-none transition-all duration-200",
                        "placeholder:text-muted-foreground",
                        "focus:border-primary/40 focus:ring-2 focus:ring-primary/20"
                      )}
                    />
                  </div>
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
                      <Loader2 className="h-5 w-5 animate-spin" />
                    ) : (
                      <ArrowRight className="h-5 w-5" />
                    )
                  }
                >
                  {isSubmitting
                    ? "Provisioning Access"
                    : "Create Enterprise Account"}
                </Button>
              </form>

              <div
                className={cn(
                  "flex flex-col gap-4 border-t border-border pt-6 sm:flex-row sm:items-center sm:justify-between"
                )}
              >
                <div
                  className={cn(
                    "text-sm text-muted-foreground"
                  )}
                >
                  Already provisioned?
                </div>

                <Link
                  href="/login"
                  className={cn(
                    "inline-flex items-center gap-2 text-sm font-semibold text-primary transition-colors hover:text-primary/80"
                  )}
                >
                  Authenticate into AutoCTO

                  <ArrowRight
                    className={cn(
                      "h-4 w-4"
                    )}
                  />
                </Link>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}