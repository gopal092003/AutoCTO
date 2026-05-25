import Link from "next/link";

import {
  Activity,
  Bot,
  FolderKanban,
  LayoutDashboard,
  ShieldCheck,
  Workflow
} from "lucide-react";

import {
  cn
} from "@/lib/utils";

import {
  Badge
} from "@/components/common/Badge";

export interface DashboardLayoutProperties {
  readonly children:
    React.ReactNode;
}

const NAVIGATION_ITEMS = [
  {
    title:
      "Overview",

    href:
      "/dashboard",

    icon:
      LayoutDashboard
  },

  {
    title:
      "Projects",

    href:
      "/projects",

    icon:
      FolderKanban
  },

  {
    title:
      "Workflow Runtime",

    href:
      "/projects/demo/workflow",

    icon:
      Workflow
  },

  {
    title:
      "Agents",

    href:
      "/projects/demo/agents",

    icon:
      Bot
  },

  {
    title:
      "Audit Timeline",

    href:
      "/projects/demo/audit",

    icon:
      ShieldCheck
  }
];

const GOVERNANCE_SIGNALS = [
  {
    title:
      "Deterministic Runtime",

    status:
      "ACTIVE"
  },

  {
    title:
      "Policy Enforcement",

    status:
      "VALIDATED"
  },

  {
    title:
      "Audit Logging",

    status:
      "SYNCHRONIZED"
  },

  {
    title:
      "Rollback Readiness",

    status:
      "AVAILABLE"
  }
];

export default function DashboardLayout({
  children
}: DashboardLayoutProperties): React.ReactElement {
  return (
    <div
      className={cn(
        "relative flex min-h-[calc(100vh-64px)] overflow-hidden"
      )}
    >
      <aside
        className={cn(
          "hidden w-[320px] shrink-0 border-r border-border/60 bg-card/30 backdrop-blur-xl xl:flex xl:flex-col"
        )}
      >
        <div
          className={cn(
            "flex flex-col gap-8 border-b border-border/60 px-6 py-8"
          )}
        >
          <div
            className={cn(
              "space-y-4"
            )}
          >
            <div
              className={cn(
                "flex items-center gap-4"
              )}
            >
              <div
                className={cn(
                  "flex h-14 w-14 items-center justify-center rounded-3xl border border-primary/20 bg-primary/10"
                )}
              >
                <Activity
                  className={cn(
                    "h-7 w-7 text-primary"
                  )}
                />
              </div>

              <div>
                <div
                  className={cn(
                    "text-sm font-semibold uppercase tracking-[0.25em] text-primary"
                  )}
                >
                  AutoCTO Runtime
                </div>

                <div
                  className={cn(
                    "mt-1 text-2xl font-black tracking-tight"
                  )}
                >
                  Dashboard
                </div>
              </div>
            </div>

            <p
              className={cn(
                "text-sm leading-8 text-muted-foreground"
              )}
            >
              Governance-aware operational workspace for
              deterministic orchestration, workflow
              execution review, deployment validation,
              audit traceability, and agent coordination.
            </p>
          </div>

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
        </div>

        <div
          className={cn(
            "flex-1 overflow-y-auto px-5 py-6"
          )}
        >
          <div
            className={cn(
              "space-y-10"
            )}
          >
            <div
              className={cn(
                "space-y-4"
              )}
            >
              <div
                className={cn(
                  "px-3 text-xs font-semibold uppercase tracking-[0.25em] text-muted-foreground"
                )}
              >
                Navigation
              </div>

              <nav
                className={cn(
                  "space-y-2"
                )}
              >
                {NAVIGATION_ITEMS.map(
                  (
                    item
                  ) => {
                    const Icon =
                      item.icon;

                    return (
                      <Link
                        key={
                          item.href
                        }
                        href={
                          item.href
                        }
                        className={cn(
                          "group flex items-center gap-4 rounded-2xl border border-transparent px-4 py-4 transition-all duration-300",
                          "hover:border-primary/20 hover:bg-primary/5"
                        )}
                      >
                        <div
                          className={cn(
                            "flex h-11 w-11 items-center justify-center rounded-2xl border border-border bg-background/70 transition-all duration-300",
                            "group-hover:border-primary/20 group-hover:bg-primary/10"
                          )}
                        >
                          <Icon
                            className={cn(
                              "h-5 w-5 text-muted-foreground transition-colors duration-300 group-hover:text-primary"
                            )}
                          />
                        </div>

                        <div
                          className={cn(
                            "flex flex-col"
                          )}
                        >
                          <span
                            className={cn(
                              "text-sm font-semibold tracking-tight"
                            )}
                          >
                            {
                              item.title
                            }
                          </span>

                          <span
                            className={cn(
                              "text-xs text-muted-foreground"
                            )}
                          >
                            Deterministic execution route
                          </span>
                        </div>
                      </Link>
                    );
                  }
                )}
              </nav>
            </div>

            <div
              className={cn(
                "space-y-4"
              )}
            >
              <div
                className={cn(
                  "px-3 text-xs font-semibold uppercase tracking-[0.25em] text-muted-foreground"
                )}
              >
                Governance Signals
              </div>

              <div
                className={cn(
                  "space-y-3"
                )}
              >
                {GOVERNANCE_SIGNALS.map(
                  (
                    signal
                  ) => {
                    return (
                      <div
                        key={
                          signal.title
                        }
                        className={cn(
                          "rounded-2xl border border-border bg-background/50 p-4"
                        )}
                      >
                        <div
                          className={cn(
                            "flex items-center justify-between gap-4"
                          )}
                        >
                          <div
                            className={cn(
                              "text-sm font-medium"
                            )}
                          >
                            {
                              signal.title
                            }
                          </div>

                          <div
                            className={cn(
                              "rounded-full border border-emerald-500/20 bg-emerald-500/10 px-2.5 py-1"
                            )}
                          >
                            <span
                              className={cn(
                                "text-[10px] font-bold uppercase tracking-[0.2em] text-emerald-400"
                              )}
                            >
                              {
                                signal.status
                              }
                            </span>
                          </div>
                        </div>
                      </div>
                    );
                  }
                )}
              </div>
            </div>
          </div>
        </div>

        <div
          className={cn(
            "border-t border-border/60 p-6"
          )}
        >
          <div
            className={cn(
              "rounded-3xl border border-primary/20 bg-primary/5 p-5"
            )}
          >
            <div
              className={cn(
                "flex items-start gap-4"
              )}
            >
              <div
                className={cn(
                  "flex h-11 w-11 items-center justify-center rounded-2xl border border-primary/20 bg-primary/10"
                )}
              >
                <ShieldCheck
                  className={cn(
                    "h-5 w-5 text-primary"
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
                  Operational Governance
                </div>

                <p
                  className={cn(
                    "text-xs leading-7 text-muted-foreground"
                  )}
                >
                  All orchestration activity is preserved
                  for audit evidence generation,
                  escalation review, deployment
                  traceability, and compliance validation.
                </p>
              </div>
            </div>
          </div>
        </div>
      </aside>

      <div
        className={cn(
          "flex min-w-0 flex-1 flex-col"
        )}
      >
        <div
          className={cn(
            "border-b border-border/60 bg-background/40 backdrop-blur-xl"
          )}
        >
          <div
            className={cn(
              "flex flex-col gap-6 px-6 py-6 lg:flex-row lg:items-center lg:justify-between"
            )}
          >
            <div
              className={cn(
                "space-y-2"
              )}
            >
              <div
                className={cn(
                  "flex flex-wrap items-center gap-3"
                )}
              >
                <Badge variant="success">
                  Runtime Operational
                </Badge>

                <Badge variant="outline">
                  Enterprise Governance
                </Badge>
              </div>

              <div>
                <h1
                  className={cn(
                    "text-3xl font-black tracking-tight"
                  )}
                >
                  Deterministic orchestration workspace
                </h1>

                <p
                  className={cn(
                    "mt-2 max-w-4xl text-sm leading-8 text-muted-foreground"
                  )}
                >
                  Coordinate workflows, monitor agent
                  execution, validate governance state,
                  inspect audit evidence, and manage
                  operational delivery pipelines through
                  enterprise-safe orchestration controls.
                </p>
              </div>
            </div>

            <div
              className={cn(
                "grid grid-cols-2 gap-4 sm:grid-cols-4"
              )}
            >
              {[
                {
                  label:
                    "Agents",

                  value:
                    "6"
                },

                {
                  label:
                    "Workflows",

                  value:
                    "24"
                },

                {
                  label:
                    "Audit Events",

                  value:
                    "504+"
                },

                {
                  label:
                    "Escalations",

                  value:
                    "0"
                }
              ].map(
                (
                  metric
                ) => {
                  return (
                    <div
                      key={
                        metric.label
                      }
                      className={cn(
                        "rounded-2xl border border-border bg-card/50 px-5 py-4 text-center backdrop-blur-sm"
                      )}
                    >
                      <div
                        className={cn(
                          "text-2xl font-black tracking-tight"
                        )}
                      >
                        {
                          metric.value
                        }
                      </div>

                      <div
                        className={cn(
                          "mt-1 text-xs font-medium uppercase tracking-[0.2em] text-muted-foreground"
                        )}
                      >
                        {
                          metric.label
                        }
                      </div>
                    </div>
                  );
                }
              )}
            </div>
          </div>
        </div>

        <main
          className={cn(
            "flex-1 overflow-x-hidden"
          )}
        >
          <div
            className={cn(
              "mx-auto w-full max-w-[1800px] px-6 py-8"
            )}
          >
            {children}
          </div>
        </main>
      </div>
    </div>
  );
}