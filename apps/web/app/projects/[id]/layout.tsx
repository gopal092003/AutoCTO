import Link from "next/link";

import {
  notFound
} from "next/navigation";

import {
  Activity,
  ArrowRight,
  Bot,
  CheckCircle2,
  Clock3,
  FolderKanban,
  GitBranch,
  Layers3,
  ShieldCheck,
  Workflow
} from "lucide-react";

import {
  cn
} from "@/lib/utils";

import {
  Badge
} from "@/components/common/Badge";

interface ProjectLayoutProperties {
  readonly children:
    React.ReactNode;

  readonly params: Promise<{
    id: string;
  }>;
}

const PROJECT_REGISTRY: Record<
  string,
  {
    readonly id: string;

    readonly name: string;

    readonly description: string;

    readonly status: string;

    readonly environment: string;

    readonly workflows: number;

    readonly agents: number;

    readonly auditEvents: number;
  }
> = {
  "platform-governance":
    {
      id:
        "platform-governance",

      name:
        "Platform Governance Runtime",

      description:
        "Enterprise orchestration governance runtime coordinating deterministic execution, audit evidence preservation, policy enforcement, rollback-safe deployments, and operational resilience workflows.",

      status:
        "ACTIVE",

      environment:
        "staging",

      workflows:
        12,

      agents:
        6,

      auditEvents:
        184
    },

  "security-orchestration":
    {
      id:
        "security-orchestration",

      name:
        "Security Orchestration Pipeline",

      description:
        "Security-first remediation and compliance validation orchestration integrating escalation workflows, vulnerability governance, and deterministic operational review.",

      status:
        "REVIEW",

      environment:
        "production",

      workflows:
        7,

      agents:
        4,

      auditEvents:
        142
    },

  "multi-agent-runtime":
    {
      id:
        "multi-agent-runtime",

      name:
        "Multi-Agent Runtime Executor",

      description:
        "Sequential orchestration runtime integrating governance-aware execution planning, observability synchronization, deterministic workflow scheduling, and audit-safe execution tracing.",

      status:
        "ESCALATED",

      environment:
        "development",

      workflows:
        5,

      agents:
        6,

      auditEvents:
        178
    }
};

function getStatusVariant(
  status: string
):
  | "success"
  | "warning"
  | "danger"
  | "outline" {
  switch (status) {
    case "ACTIVE":
      return "success";

    case "ESCALATED":
      return "danger";

    case "REVIEW":
      return "warning";

    default:
      return "outline";
  }
}

export default async function ProjectLayout({
  children,
  params
}: ProjectLayoutProperties):
  Promise<React.ReactElement> {
  const resolvedParams =
    await params;

  const project =
    PROJECT_REGISTRY[
      resolvedParams.id
    ];

  if (!project) {
    notFound();
  }

  return (
    <div
      className={cn(
        "flex flex-col gap-8"
      )}
    >
      <section
        className={cn(
          "rounded-[36px] border border-border bg-card/60 p-8 backdrop-blur-sm"
        )}
      >
        <div
          className={cn(
            "flex flex-col gap-8 xl:flex-row xl:items-start xl:justify-between"
          )}
        >
          <div
            className={cn(
              "max-w-5xl space-y-6"
            )}
          >
            <div
              className={cn(
                "flex flex-wrap items-center gap-3"
              )}
            >
              <Badge
                variant={getStatusVariant(
                  project.status
                )}
              >
                {project.status}
              </Badge>

              <Badge variant="outline">
                Deterministic Runtime
              </Badge>

              <Badge variant="terminal">
                Governance Preserved
              </Badge>
            </div>

            <div
              className={cn(
                "space-y-4"
              )}
            >
              <div
                className={cn(
                  "flex items-center gap-5"
                )}
              >
                <div
                  className={cn(
                    "flex h-20 w-20 items-center justify-center rounded-[30px] border border-primary/20 bg-primary/10"
                  )}
                >
                  <FolderKanban
                    className={cn(
                      "h-10 w-10 text-primary"
                    )}
                  />
                </div>

                <div>
                  <div
                    className={cn(
                      "text-sm font-semibold uppercase tracking-[0.25em] text-primary"
                    )}
                  >
                    Project Workspace
                  </div>

                  <h1
                    className={cn(
                      "mt-2 text-5xl font-black tracking-tight"
                    )}
                  >
                    {project.name}
                  </h1>
                </div>
              </div>

              <p
                className={cn(
                  "max-w-5xl text-sm leading-9 text-muted-foreground sm:text-base"
                )}
              >
                {project.description}
              </p>
            </div>

            <div
              className={cn(
                "flex flex-wrap items-center gap-3"
              )}
            >
              <div
                className={cn(
                  "flex items-center gap-2 rounded-full border border-emerald-500/20 bg-emerald-500/10 px-4 py-2"
                )}
              >
                <CheckCircle2
                  className={cn(
                    "h-4 w-4 text-emerald-400"
                  )}
                />

                <span
                  className={cn(
                    "text-xs font-semibold uppercase tracking-[0.15em] text-emerald-400"
                  )}
                >
                  Governance Validated
                </span>
              </div>

              <div
                className={cn(
                  "flex items-center gap-2 rounded-full border border-primary/20 bg-primary/10 px-4 py-2"
                )}
              >
                <GitBranch
                  className={cn(
                    "h-4 w-4 text-primary"
                  )}
                />

                <span
                  className={cn(
                    "text-xs font-semibold uppercase tracking-[0.15em] text-primary"
                  )}
                >
                  Rollback Compatible
                </span>
              </div>

              <div
                className={cn(
                  "flex items-center gap-2 rounded-full border border-border bg-background px-4 py-2"
                )}
              >
                <Clock3
                  className={cn(
                    "h-4 w-4 text-muted-foreground"
                  )}
                />

                <span
                  className={cn(
                    "text-xs font-semibold uppercase tracking-[0.15em] text-muted-foreground"
                  )}
                >
                  Sequential Execution
                </span>
              </div>
            </div>
          </div>

          <div
            className={cn(
              "grid grid-cols-2 gap-4 lg:grid-cols-4"
            )}
          >
            {[
              {
                label:
                  "Workflows",

                value:
                  project.workflows,

                icon:
                  Workflow
              },

              {
                label:
                  "Agents",

                value:
                  project.agents,

                icon:
                  Bot
              },

              {
                label:
                  "Audit Events",

                value:
                  project.auditEvents,

                icon:
                  Activity
              },

              {
                label:
                  "Environment",

                value:
                  project.environment.toUpperCase(),

                icon:
                  Layers3
              }
            ].map(
              (
                metric
              ) => {
                const Icon =
                  metric.icon;

                return (
                  <div
                    key={
                      metric.label
                    }
                    className={cn(
                      "rounded-2xl border border-border bg-background/50 px-5 py-5 text-center"
                    )}
                  >
                    <div
                      className={cn(
                        "mx-auto flex h-12 w-12 items-center justify-center rounded-2xl border border-primary/20 bg-primary/10"
                      )}
                    >
                      <Icon
                        className={cn(
                          "h-6 w-6 text-primary"
                        )}
                      />
                    </div>

                    <div
                      className={cn(
                        "mt-4 text-2xl font-black tracking-tight"
                      )}
                    >
                      {
                        metric.value
                      }
                    </div>

                    <div
                      className={cn(
                        "mt-1 text-[10px] font-semibold uppercase tracking-[0.2em] text-muted-foreground"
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
      </section>

      <section
        className={cn(
          "rounded-[32px] border border-border bg-card/60 p-5 backdrop-blur-sm"
        )}
      >
        <div
          className={cn(
            "flex flex-col gap-4 xl:flex-row xl:items-center xl:justify-between"
          )}
        >
          <div
            className={cn(
              "flex flex-wrap items-center gap-3"
            )}
          >
            {[
              {
                href:
                  `/projects/${project.id}`,

                label:
                  "Overview"
              },

              {
                href:
                  `/projects/${project.id}/agents`,

                label:
                  "Agents"
              },

              {
                href:
                  `/projects/${project.id}/workflow`,

                label:
                  "Workflow"
              },

              {
                href:
                  `/projects/${project.id}/audit`,

                label:
                  "Audit"
              },

              {
                href:
                  `/projects/${project.id}/deploy`,

                label:
                  "Deploy"
              }
            ].map(
              (
                item
              ) => {
                return (
                  <Link
                    key={
                      item.href
                    }
                    href={
                      item.href
                    }
                    className={cn(
                      "group inline-flex items-center gap-3 rounded-2xl border border-border bg-background/60 px-5 py-4 transition-all duration-300",
                      "hover:border-primary/20 hover:bg-primary/5"
                    )}
                  >
                    <span
                      className={cn(
                        "text-sm font-semibold tracking-tight transition-colors duration-300 group-hover:text-primary"
                      )}
                    >
                      {
                        item.label
                      }
                    </span>

                    <ArrowRight
                      className={cn(
                        "h-4 w-4 text-muted-foreground transition-all duration-300 group-hover:translate-x-1 group-hover:text-primary"
                      )}
                    />
                  </Link>
                );
              }
            )}
          </div>

          <div
            className={cn(
              "flex flex-wrap items-center gap-3"
            )}
          >
            <div
              className={cn(
                "flex items-center gap-2 rounded-full border border-emerald-500/20 bg-emerald-500/10 px-3 py-1.5"
              )}
            >
              <ShieldCheck
                className={cn(
                  "h-4 w-4 text-emerald-400"
                )}
              />

              <span
                className={cn(
                  "text-xs font-semibold uppercase tracking-[0.2em] text-emerald-400"
                )}
              >
                Audit Safe
              </span>
            </div>

            <div
              className={cn(
                "flex items-center gap-2 rounded-full border border-primary/20 bg-primary/10 px-3 py-1.5"
              )}
            >
              <Workflow
                className={cn(
                  "h-4 w-4 text-primary"
                )}
              />

              <span
                className={cn(
                  "text-xs font-semibold uppercase tracking-[0.2em] text-primary"
                )}
              >
                Deterministic Execution
              </span>
            </div>
          </div>
        </div>
      </section>

      <main
        className={cn(
          "flex flex-col gap-8"
        )}
      >
        {children}
      </main>
    </div>
  );
}