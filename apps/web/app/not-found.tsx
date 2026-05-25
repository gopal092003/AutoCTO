import Link from "next/link";

import {
  AlertTriangle,
  ArrowLeft,
  Compass,
  FileSearch,
  ShieldAlert
} from "lucide-react";

import {
  cn
} from "@/lib/utils";

import {
  Button
} from "@/components/common/Button";

import {
  Badge
} from "@/components/common/Badge";

const RECOVERY_ACTIONS = [
  {
    title:
      "Return to Dashboard",

    description:
      "Navigate back to the primary orchestration workspace and continue deterministic execution review.",

    href: "/",

    icon: ArrowLeft
  },

  {
    title:
      "Inspect Projects",

    description:
      "Review active projects, governance state, audit evidence, and workflow execution history.",

    href: "/projects",

    icon: FileSearch
  },

  {
    title:
      "Review Workflow Runtime",

    description:
      "Validate orchestration paths, escalation states, rollback checkpoints, and execution dependencies.",

    href: "/projects/demo/workflow",

    icon: Compass
  }
];

export default function NotFound():
  React.ReactElement {
  return (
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
            "absolute inset-0 bg-[radial-gradient(circle_at_top,rgba(59,130,246,0.12),transparent_45%)]"
          )}
        />

        <div
          className={cn(
            "absolute right-0 top-0 h-[500px] w-[500px] rounded-full bg-primary/10 blur-3xl"
          )}
        />

        <div
          className={cn(
            "absolute bottom-0 left-0 h-[450px] w-[450px] rounded-full bg-cyan-500/10 blur-3xl"
          )}
        />
      </div>

      <div
        className={cn(
          "relative z-10 flex w-full max-w-5xl flex-col gap-10 rounded-[36px] border border-border bg-card/75 p-10 shadow-2xl backdrop-blur-xl"
        )}
      >
        <div
          className={cn(
            "flex flex-col gap-10 xl:flex-row xl:items-start xl:justify-between"
          )}
        >
          <div
            className={cn(
              "max-w-3xl space-y-6"
            )}
          >
            <div
              className={cn(
                "flex flex-wrap items-center gap-3"
              )}
            >
              <Badge variant="danger">
                404 Escalation
              </Badge>

              <Badge variant="outline">
                Resource Not Found
              </Badge>

              <Badge variant="warning">
                Governance Safe Halt
              </Badge>
            </div>

            <div
              className={cn(
                "space-y-5"
              )}
            >
              <div
                className={cn(
                  "flex items-center gap-5"
                )}
              >
                <div
                  className={cn(
                    "flex h-20 w-20 items-center justify-center rounded-[28px] border border-primary/20 bg-primary/10"
                  )}
                >
                  <ShieldAlert
                    className={cn(
                      "h-10 w-10 text-primary"
                    )}
                  />
                </div>

                <div>
                  <div
                    className={cn(
                      "text-sm font-semibold uppercase tracking-[0.3em] text-primary"
                    )}
                  >
                    AutoCTO Runtime
                  </div>

                  <h1
                    className={cn(
                      "mt-2 text-5xl font-black tracking-tight sm:text-6xl"
                    )}
                  >
                    Requested resource
                    not found.
                  </h1>
                </div>
              </div>

              <p
                className={cn(
                  "text-base leading-9 text-muted-foreground sm:text-lg"
                )}
              >
                The requested workflow,
                orchestration resource,
                deployment artifact,
                audit trace, or runtime
                route could not be resolved.
                Deterministic execution
                safeguards prevented
                invalid navigation and
                halted continuation to
                preserve governance
                integrity and operational
                traceability.
              </p>
            </div>
          </div>

          <div
            className={cn(
              "w-full max-w-sm rounded-3xl border border-border bg-background/60 p-6"
            )}
          >
            <div
              className={cn(
                "flex items-center gap-4"
              )}
            >
              <div
                className={cn(
                  "flex h-14 w-14 items-center justify-center rounded-2xl border border-amber-500/20 bg-amber-500/10"
                )}
              >
                <AlertTriangle
                  className={cn(
                    "h-7 w-7 text-amber-400"
                  )}
                />
              </div>

              <div>
                <div
                  className={cn(
                    "font-semibold"
                  )}
                >
                  Runtime Status
                </div>

                <div
                  className={cn(
                    "mt-1 text-sm text-muted-foreground"
                  )}
                >
                  Safe navigation recovery
                  available
                </div>
              </div>
            </div>

            <div
              className={cn(
                "mt-6 space-y-4"
              )}
            >
              {[
                "Invalid route access blocked",
                "Governance state preserved",
                "Execution context retained",
                "Audit integrity maintained"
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
                        "flex items-center gap-3 rounded-2xl border border-border bg-card/70 px-4 py-3"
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
        </div>

        <div
          className={cn(
            "grid grid-cols-1 gap-5 xl:grid-cols-3"
          )}
        >
          {RECOVERY_ACTIONS.map(
            (
              action
            ) => {
              const Icon =
                action.icon;

              return (
                <Link
                  key={
                    action.title
                  }
                  href={
                    action.href
                  }
                  className={cn(
                    "group rounded-3xl border border-border bg-background/50 p-6 transition-all duration-300",
                    "hover:-translate-y-1 hover:border-primary/30 hover:bg-card/70"
                  )}
                >
                  <div
                    className={cn(
                      "flex h-14 w-14 items-center justify-center rounded-2xl border border-primary/20 bg-primary/10 transition-all duration-300",
                      "group-hover:scale-105"
                    )}
                  >
                    <Icon
                      className={cn(
                        "h-7 w-7 text-primary"
                      )}
                    />
                  </div>

                  <div
                    className={cn(
                      "mt-6 space-y-3"
                    )}
                  >
                    <div
                      className={cn(
                        "text-xl font-semibold tracking-tight"
                      )}
                    >
                      {
                        action.title
                      }
                    </div>

                    <p
                      className={cn(
                        "text-sm leading-8 text-muted-foreground"
                      )}
                    >
                      {
                        action.description
                      }
                    </p>
                  </div>

                  <div
                    className={cn(
                      "mt-6 flex items-center gap-2 text-sm font-semibold text-primary"
                    )}
                  >
                    Continue

                    <ArrowLeft
                      className={cn(
                        "h-4 w-4 rotate-180 transition-transform duration-300 group-hover:translate-x-1"
                      )}
                    />
                  </div>
                </Link>
              );
            }
          )}
        </div>

        <div
          className={cn(
            "flex flex-col gap-6 rounded-3xl border border-border bg-background/60 p-8 xl:flex-row xl:items-center xl:justify-between"
          )}
        >
          <div
            className={cn(
              "space-y-2"
            )}
          >
            <div
              className={cn(
                "text-lg font-semibold tracking-tight"
              )}
            >
              Deterministic recovery workflow available
            </div>

            <p
              className={cn(
                "max-w-3xl text-sm leading-8 text-muted-foreground"
              )}
            >
              AutoCTO prevented undefined execution paths and
              maintained audit-safe runtime guarantees. Continue
              through validated orchestration routes or restore a
              known governance-approved execution context.
            </p>
          </div>

          <div
            className={cn(
              "flex flex-wrap items-center gap-3"
            )}
          >
            <Link href="/">
              <Button
                leftIcon={
                  <ArrowLeft className="h-4 w-4" />
                }
              >
                Return Home
              </Button>
            </Link>

            <Link href="/projects">
              <Button
                variant="outline"
                leftIcon={
                  <Compass className="h-4 w-4" />
                }
              >
                Open Projects
              </Button>
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}