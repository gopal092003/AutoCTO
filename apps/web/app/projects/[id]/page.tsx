import Link from "next/link";

import {
  notFound
} from "next/navigation";

import {
  Activity,
  AlertTriangle,
  ArrowRight,
  Bot,
  CheckCircle2,
  Clock3,
  FileText,
  GitBranch,
  Layers3,
  Rocket,
  ShieldCheck,
  Workflow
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

interface ProjectPageProperties {
  readonly params: Promise<{
    id: string;
  }>;
}

const PROJECTS: Record<
  string,
  {
    readonly id: string;

    readonly name: string;

    readonly description: string;

    readonly status: string;

    readonly governanceState: string;

    readonly deploymentState: string;

    readonly activeWorkflow: string;

    readonly leadAgents: string[];

    readonly auditCoverage: string;

    readonly observability: string;
  }
> = {
  "platform-governance":
    {
      id:
        "platform-governance",

      name:
        "Platform Governance Runtime",

      description:
        "Enterprise orchestration governance platform coordinating deterministic execution, audit evidence preservation, policy enforcement, rollback-safe deployments, and operational resilience.",

      status:
        "ACTIVE",

      governanceState:
        "VALIDATED",

      deploymentState:
        "READY",

      activeWorkflow:
        "startup-mvp.yaml",

      leadAgents:
        [
          "CEO Agent",
          "CTO Agent",
          "Reviewer Agent"
        ],

      auditCoverage:
        "98.4%",

      observability:
        "SYNCHRONIZED"
    },

  "security-orchestration":
    {
      id:
        "security-orchestration",

      name:
        "Security Orchestration Pipeline",

      description:
        "Security-first remediation workflows integrating vulnerability governance, deterministic escalation handling, and compliance-aware operational review.",

      status:
        "REVIEW",

      governanceState:
        "UNDER_REVIEW",

      deploymentState:
        "PENDING_APPROVAL",

      activeWorkflow:
        "security-audit.yaml",

      leadAgents:
        [
          "Security Agent",
          "Reviewer Agent"
        ],

      auditCoverage:
        "99.1%",

      observability:
        "ACTIVE"
    },

  "multi-agent-runtime":
    {
      id:
        "multi-agent-runtime",

      name:
        "Multi-Agent Runtime Executor",

      description:
        "Sequential orchestration runtime integrating governance-aware execution planning, deterministic scheduling, observability synchronization, and operational resilience.",

      status:
        "ESCALATED",

      governanceState:
        "ESCALATED",

      deploymentState:
        "BLOCKED",

      activeWorkflow:
        "fullstack.yaml",

      leadAgents:
        [
          "Engineer Agent",
          "DevOps Agent",
          "Security Agent"
        ],

      auditCoverage:
        "96.2%",

      observability:
        "DEGRADED"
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
    case "VALIDATED":
    case "READY":
      return "success";

    case "ESCALATED":
    case "BLOCKED":
      return "danger";

    case "REVIEW":
    case "UNDER_REVIEW":
    case "PENDING_APPROVAL":
      return "warning";

    default:
      return "outline";
  }
}

export default async function ProjectPage({
  params
}: ProjectPageProperties):
  Promise<React.ReactElement> {
  const resolvedParams =
    await params;

  const project =
    PROJECTS[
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
          "grid grid-cols-1 gap-8 xl:grid-cols-[1.15fr_0.85fr]"
        )}
      >
        <div
          className={cn(
            "rounded-[36px] border border-border bg-card/60 p-8 backdrop-blur-sm"
          )}
        >
          <div
            className={cn(
              "flex flex-col gap-8"
            )}
          >
            <div
              className={cn(
                "flex flex-col gap-6 xl:flex-row xl:items-start xl:justify-between"
              )}
            >
              <div
                className={cn(
                  "space-y-5"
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
                    {
                      project.status
                    }
                  </Badge>

                  <Badge variant="outline">
                    Enterprise Runtime
                  </Badge>

                  <Badge variant="terminal">
                    Audit Safe
                  </Badge>
                </div>

                <div>
                  <h2
                    className={cn(
                      "text-4xl font-black tracking-tight"
                    )}
                  >
                    {
                      project.name
                    }
                  </h2>

                  <p
                    className={cn(
                      "mt-4 max-w-4xl text-sm leading-9 text-muted-foreground sm:text-base"
                    )}
                  >
                    {
                      project.description
                    }
                  </p>
                </div>
              </div>

              <div
                className={cn(
                  "rounded-3xl border border-primary/20 bg-primary/5 p-5"
                )}
              >
                <div
                  className={cn(
                    "flex items-center gap-4"
                  )}
                >
                  <div
                    className={cn(
                      "flex h-14 w-14 items-center justify-center rounded-2xl border border-primary/20 bg-primary/10"
                    )}
                  >
                    <Workflow
                      className={cn(
                        "h-7 w-7 text-primary"
                      )}
                    />
                  </div>

                  <div>
                    <div
                      className={cn(
                        "text-xs font-semibold uppercase tracking-[0.2em] text-primary"
                      )}
                    >
                      Active Workflow
                    </div>

                    <div
                      className={cn(
                        "mt-2 text-lg font-black tracking-tight"
                      )}
                    >
                      {
                        project.activeWorkflow
                      }
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div
              className={cn(
                "grid grid-cols-1 gap-5 lg:grid-cols-2"
              )}
            >
              {[
                {
                  title:
                    "Governance State",

                  value:
                    project.governanceState,

                  icon:
                    ShieldCheck
                },

                {
                  title:
                    "Deployment State",

                  value:
                    project.deploymentState,

                  icon:
                    Rocket
                },

                {
                  title:
                    "Audit Coverage",

                  value:
                    project.auditCoverage,

                  icon:
                    FileText
                },

                {
                  title:
                    "Observability",

                  value:
                    project.observability,

                  icon:
                    Activity
                }
              ].map(
                (
                  item
                ) => {
                  const Icon =
                    item.icon;

                  return (
                    <div
                      key={
                        item.title
                      }
                      className={cn(
                        "rounded-3xl border border-border bg-background/50 p-6"
                      )}
                    >
                      <div
                        className={cn(
                          "flex items-start justify-between gap-4"
                        )}
                      >
                        <div
                          className={cn(
                            "space-y-3"
                          )}
                        >
                          <div
                            className={cn(
                              "text-xs font-semibold uppercase tracking-[0.2em] text-muted-foreground"
                            )}
                          >
                            {
                              item.title
                            }
                          </div>

                          <div
                            className={cn(
                              "text-2xl font-black tracking-tight"
                            )}
                          >
                            {
                              item.value
                            }
                          </div>
                        </div>

                        <div
                          className={cn(
                            "flex h-12 w-12 items-center justify-center rounded-2xl border border-primary/20 bg-primary/10"
                          )}
                        >
                          <Icon
                            className={cn(
                              "h-6 w-6 text-primary"
                            )}
                          />
                        </div>
                      </div>
                    </div>
                  );
                }
              )}
            </div>

            <div
              className={cn(
                "rounded-3xl border border-border bg-background/50 p-6"
              )}
            >
              <div
                className={cn(
                  "flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between"
                )}
              >
                <div
                  className={cn(
                    "space-y-3"
                  )}
                >
                  <div
                    className={cn(
                      "text-sm font-semibold uppercase tracking-[0.2em] text-primary"
                    )}
                  >
                    Runtime Coordination
                  </div>

                  <div
                    className={cn(
                      "flex flex-wrap items-center gap-3"
                    )}
                  >
                    {project.leadAgents.map(
                      (
                        agent
                      ) => {
                        return (
                          <div
                            key={
                              agent
                            }
                            className={cn(
                              "flex items-center gap-2 rounded-full border border-primary/20 bg-primary/10 px-4 py-2"
                            )}
                          >
                            <Bot
                              className={cn(
                                "h-4 w-4 text-primary"
                              )}
                            />

                            <span
                              className={cn(
                                "text-xs font-semibold uppercase tracking-[0.15em] text-primary"
                              )}
                            >
                              {
                                agent
                              }
                            </span>
                          </div>
                        );
                      }
                    )}
                  </div>
                </div>

                <Link
                  href={`/projects/${project.id}/agents`}
                >
                  <Button
                    rightIcon={
                      <ArrowRight className="h-4 w-4" />
                    }
                  >
                    Inspect Agents
                  </Button>
                </Link>
              </div>
            </div>
          </div>
        </div>

        <div
          className={cn(
            "flex flex-col gap-8"
          )}
        >
          <div
            className={cn(
              "rounded-[36px] border border-border bg-card/60 p-8 backdrop-blur-sm"
            )}
          >
            <div
              className={cn(
                "flex items-center gap-4"
              )}
            >
              <div
                className={cn(
                  "flex h-14 w-14 items-center justify-center rounded-2xl border border-primary/20 bg-primary/10"
                )}
              >
                <ShieldCheck
                  className={cn(
                    "h-7 w-7 text-primary"
                  )}
                />
              </div>

              <div>
                <div
                  className={cn(
                    "text-sm font-semibold uppercase tracking-[0.2em] text-primary"
                  )}
                >
                  Governance Controls
                </div>

                <h2
                  className={cn(
                    "mt-1 text-2xl font-black tracking-tight"
                  )}
                >
                  Operational safeguards
                </h2>
              </div>
            </div>

            <div
              className={cn(
                "mt-8 space-y-4"
              )}
            >
              {[
                "ExecutionPolicyEngine validation enforced before runtime execution",
                "Guardrail escalation workflows synchronized across orchestration stages",
                "Deterministic sequential execution preserved for audit-safe delivery",
                "Rollback checkpoints preserved before deployment mutation",
                "Reviewer Agent governance approval mandatory before release promotion",
                "Structured observability and execution traceability enabled"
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
                        "flex items-start gap-4 rounded-2xl border border-border bg-background/50 p-5"
                      )}
                    >
                      <div
                        className={cn(
                          "mt-1 flex h-9 w-9 shrink-0 items-center justify-center rounded-2xl border border-emerald-500/20 bg-emerald-500/10"
                        )}
                      >
                        <CheckCircle2
                          className={cn(
                            "h-4 w-4 text-emerald-400"
                          )}
                        />
                      </div>

                      <div
                        className={cn(
                          "text-sm leading-8 text-muted-foreground"
                        )}
                      >
                        {item}
                      </div>
                    </div>
                  );
                }
              )}
            </div>
          </div>

          <div
            className={cn(
              "rounded-[36px] border border-border bg-card/60 p-8 backdrop-blur-sm"
            )}
          >
            <div
              className={cn(
                "flex items-center gap-4"
              )}
            >
              <div
                className={cn(
                  "flex h-14 w-14 items-center justify-center rounded-2xl border border-primary/20 bg-primary/10"
                )}
              >
                <AlertTriangle
                  className={cn(
                    "h-7 w-7 text-primary"
                  )}
                />
              </div>

              <div>
                <div
                  className={cn(
                    "text-sm font-semibold uppercase tracking-[0.2em] text-primary"
                  )}
                >
                  Runtime Events
                </div>

                <h2
                  className={cn(
                    "mt-1 text-2xl font-black tracking-tight"
                  )}
                >
                  Operational activity
                </h2>
              </div>
            </div>

            <div
              className={cn(
                "mt-8 space-y-5"
              )}
            >
              {[
                {
                  title:
                    "Execution policy validation completed",

                  timestamp:
                    "4 minutes ago",

                  icon:
                    CheckCircle2
                },

                {
                  title:
                    "Audit evidence snapshot synchronized",

                  timestamp:
                    "9 minutes ago",

                  icon:
                    Layers3
                },

                {
                  title:
                    "Deployment rollback checkpoint preserved",

                  timestamp:
                    "14 minutes ago",

                  icon:
                    GitBranch
                },

                {
                  title:
                    "Governance escalation review updated",

                  timestamp:
                    "21 minutes ago",

                  icon:
                    AlertTriangle
                }
              ].map(
                (
                  event
                ) => {
                  const Icon =
                    event.icon;

                  return (
                    <div
                      key={
                        event.title
                      }
                      className={cn(
                        "rounded-2xl border border-border bg-background/50 p-5"
                      )}
                    >
                      <div
                        className={cn(
                          "flex items-start gap-4"
                        )}
                      >
                        <div
                          className={cn(
                            "flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl border border-primary/20 bg-primary/10"
                          )}
                        >
                          <Icon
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
                              "font-semibold leading-7"
                            )}
                          >
                            {
                              event.title
                            }
                          </div>

                          <div
                            className={cn(
                              "flex items-center gap-2 text-xs text-muted-foreground"
                            )}
                          >
                            <Clock3
                              className={cn(
                                "h-3.5 w-3.5"
                              )}
                            />

                            {
                              event.timestamp
                            }
                          </div>
                        </div>
                      </div>
                    </div>
                  );
                }
              )}
            </div>
          </div>
        </div>
      </section>

      <section
        className={cn(
          "grid grid-cols-1 gap-6 xl:grid-cols-4"
        )}
      >
        {[
          {
            title:
              "Workflow Runtime",

            description:
              "Inspect deterministic orchestration execution graphs, sequential stage validation, and escalation handling workflows.",

            href:
              `/projects/${project.id}/workflow`,

            icon:
              Workflow
          },

          {
            title:
              "Agent Coordination",

            description:
              "Monitor multi-agent orchestration, governance state transitions, and operational execution responsibilities.",

            href:
              `/projects/${project.id}/agents`,

            icon:
              Bot
          },

          {
            title:
              "Audit Timeline",

            description:
              "Review immutable execution logs, governance decisions, evidence preservation, and operational traceability.",

            href:
              `/projects/${project.id}/audit`,

            icon:
              ShieldCheck
          },

          {
            title:
              "Deployment Operations",

            description:
              "Coordinate rollback-safe release orchestration, deployment approvals, observability synchronization, and runtime validation.",

            href:
              `/projects/${project.id}/deploy`,

            icon:
              Rocket
          }
        ].map(
          (
            item
          ) => {
            const Icon =
              item.icon;

            return (
              <Link
                key={
                  item.title
                }
                href={
                  item.href
                }
                className={cn(
                  "group rounded-[32px] border border-border bg-card/60 p-7 transition-all duration-300 hover:border-primary/20 hover:bg-card/80"
                )}
              >
                <div
                  className={cn(
                    "flex h-14 w-14 items-center justify-center rounded-2xl border border-primary/20 bg-primary/10 transition-all duration-300 group-hover:scale-105"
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
                    "mt-7 space-y-4"
                  )}
                >
                  <div
                    className={cn(
                      "text-2xl font-black tracking-tight"
                    )}
                  >
                    {
                      item.title
                    }
                  </div>

                  <p
                    className={cn(
                      "text-sm leading-8 text-muted-foreground"
                    )}
                  >
                    {
                      item.description
                    }
                  </p>
                </div>

                <div
                  className={cn(
                    "mt-8 flex items-center gap-2 text-sm font-semibold text-primary"
                  )}
                >
                  Open Workspace

                  <ArrowRight
                    className={cn(
                      "h-4 w-4 transition-transform duration-300 group-hover:translate-x-1"
                    )}
                  />
                </div>
              </Link>
            );
          }
        )}
      </section>
    </div>
  );
}