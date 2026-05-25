import Link from "next/link";

import {
  notFound
} from "next/navigation";

import {
  Activity,
  AlertTriangle,
  ArrowRight,
  BrainCircuit,
  CheckCircle2,
  Clock3,
  Cpu,
  GitBranch,
  ShieldCheck,
  Sparkles,
  Terminal,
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

interface ProjectAgentsPageProperties {
  readonly params: Promise<{
    id: string;
  }>;
}

const PROJECTS: Record<
  string,
  {
    readonly id: string;

    readonly name: string;
  }
> = {
  "platform-governance":
    {
      id:
        "platform-governance",

      name:
        "Platform Governance Runtime"
    },

  "security-orchestration":
    {
      id:
        "security-orchestration",

      name:
        "Security Orchestration Pipeline"
    },

  "multi-agent-runtime":
    {
      id:
        "multi-agent-runtime",

      name:
        "Multi-Agent Runtime Executor"
    }
};

const AGENTS = [
  {
    id:
      "ceo-agent",

    name:
      "CEO Agent",

    role:
      "Strategic planning and roadmap governance",

    status:
      "ACTIVE",

    workflow:
      "startup-mvp.yaml",

    runtime:
      "Operational",

    decisions:
      84,

    escalations:
      1,

    latency:
      "142ms",

    icon:
      BrainCircuit
  },

  {
    id:
      "cto-agent",

    name:
      "CTO Agent",

    role:
      "Architecture generation and infrastructure governance",

    status:
      "VALIDATED",

    workflow:
      "api-only.yaml",

    runtime:
      "Synchronized",

    decisions:
      67,

    escalations:
      0,

    latency:
      "118ms",

    icon:
      Cpu
  },

  {
    id:
      "engineer-agent",

    name:
      "Engineer Agent",

    role:
      "Deterministic implementation and runtime instrumentation",

    status:
      "RUNNING",

    workflow:
      "fullstack.yaml",

    runtime:
      "Executing",

    decisions:
      192,

    escalations:
      2,

    latency:
      "201ms",

    icon:
      Terminal
  },

  {
    id:
      "security-agent",

    name:
      "Security Agent",

    role:
      "Security governance and compliance-aware validation",

    status:
      "SECURE",

    workflow:
      "security-audit.yaml",

    runtime:
      "Protected",

    decisions:
      116,

    escalations:
      0,

    latency:
      "129ms",

    icon:
      ShieldCheck
  },

  {
    id:
      "devops-agent",

    name:
      "DevOps Agent",

    role:
      "Infrastructure orchestration and rollback-safe deployment",

    status:
      "READY",

    workflow:
      "deployment-runtime.yaml",

    runtime:
      "Provisioned",

    decisions:
      54,

    escalations:
      1,

    latency:
      "163ms",

    icon:
      GitBranch
  },

  {
    id:
      "reviewer-agent",

    name:
      "Reviewer Agent",

    role:
      "Governance validation and operational release approval",

    status:
      "APPROVED",

    workflow:
      "release-review.yaml",

    runtime:
      "Validated",

    decisions:
      104,

    escalations:
      0,

    latency:
      "111ms",

    icon:
      CheckCircle2
  }
];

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
    case "SECURE":
    case "READY":
    case "APPROVED":
      return "success";

    case "RUNNING":
      return "warning";

    default:
      return "outline";
  }
}

export default async function ProjectAgentsPage({
  params
}: ProjectAgentsPageProperties):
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
          "rounded-[36px] border border-border bg-card/60 p-8 backdrop-blur-sm"
        )}
      >
        <div
          className={cn(
            "flex flex-col gap-8 xl:flex-row xl:items-center xl:justify-between"
          )}
        >
          <div
            className={cn(
              "max-w-5xl space-y-5"
            )}
          >
            <div
              className={cn(
                "flex flex-wrap items-center gap-3"
              )}
            >
              <Badge variant="success">
                Multi-Agent Runtime
              </Badge>

              <Badge variant="outline">
                Deterministic Coordination
              </Badge>

              <Badge variant="terminal">
                Governance Preserved
              </Badge>
            </div>

            <div>
              <h1
                className={cn(
                  "text-4xl font-black tracking-tight"
                )}
              >
                Agent orchestration workspace
              </h1>

              <p
                className={cn(
                  "mt-4 text-sm leading-9 text-muted-foreground sm:text-base"
                )}
              >
                Monitor autonomous orchestration agents,
                deterministic execution states,
                governance validation, escalation
                workflows, audit traceability,
                rollback-safe operations, and structured
                enterprise runtime coordination for{" "}
                <span
                  className={cn(
                    "font-semibold text-foreground"
                  )}
                >
                  {project.name}
                </span>
                .
              </p>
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
                  "Operational Agents",

                value:
                  "6",

                icon:
                  Workflow
              },

              {
                label:
                  "Execution Events",

                value:
                  "617",

                icon:
                  Activity
              },

              {
                label:
                  "Escalations",

                value:
                  "4",

                icon:
                  AlertTriangle
              },

              {
                label:
                  "Runtime State",

                value:
                  "SYNC",

                icon:
                  Sparkles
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
              "flex flex-col gap-6 border-b border-border pb-8 lg:flex-row lg:items-center lg:justify-between"
            )}
          >
            <div
              className={cn(
                "space-y-3"
              )}
            >
              <div
                className={cn(
                  "flex items-center gap-3"
                )}
              >
                <Badge variant="outline">
                  Coordinated Agents
                </Badge>

                <Badge variant="success">
                  Runtime Active
                </Badge>
              </div>

              <div>
                <h2
                  className={cn(
                    "text-3xl font-black tracking-tight"
                  )}
                >
                  Deterministic orchestration agents
                </h2>

                <p
                  className={cn(
                    "mt-2 max-w-4xl text-sm leading-8 text-muted-foreground"
                  )}
                >
                  Enterprise-safe autonomous coordination
                  runtime integrating policy validation,
                  audit-safe execution, observability
                  synchronization, rollback compatibility,
                  and governance-aware operational
                  workflows.
                </p>
              </div>
            </div>

            <Link
              href={`/projects/${project.id}/workflow`}
            >
              <Button
                rightIcon={
                  <ArrowRight className="h-4 w-4" />
                }
              >
                Open Workflow
              </Button>
            </Link>
          </div>

          <div
            className={cn(
              "mt-8 space-y-6"
            )}
          >
            {AGENTS.map(
              (
                agent
              ) => {
                const Icon =
                  agent.icon;

                return (
                  <div
                    key={
                      agent.id
                    }
                    className={cn(
                      "rounded-[32px] border border-border bg-background/50 p-7 transition-all duration-300 hover:border-primary/20 hover:bg-card/70"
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
                            "flex items-start gap-5"
                          )}
                        >
                          <div
                            className={cn(
                              "flex h-16 w-16 shrink-0 items-center justify-center rounded-[28px] border border-primary/20 bg-primary/10"
                            )}
                          >
                            <Icon
                              className={cn(
                                "h-8 w-8 text-primary"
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
                                "flex flex-wrap items-center gap-3"
                              )}
                            >
                              <div
                                className={cn(
                                  "text-2xl font-black tracking-tight"
                                )}
                              >
                                {
                                  agent.name
                                }
                              </div>

                              <Badge
                                variant={getStatusVariant(
                                  agent.status
                                )}
                              >
                                {
                                  agent.status
                                }
                              </Badge>
                            </div>

                            <p
                              className={cn(
                                "max-w-3xl text-sm leading-8 text-muted-foreground"
                              )}
                            >
                              {
                                agent.role
                              }
                            </p>
                          </div>
                        </div>

                        <div
                          className={cn(
                            "flex flex-wrap items-center gap-3"
                          )}
                        >
                          <div
                            className={cn(
                              "rounded-full border border-primary/20 bg-primary/10 px-4 py-2"
                            )}
                          >
                            <span
                              className={cn(
                                "text-[10px] font-bold uppercase tracking-[0.2em] text-primary"
                              )}
                            >
                              {
                                agent.runtime
                              }
                            </span>
                          </div>

                          <div
                            className={cn(
                              "rounded-full border border-emerald-500/20 bg-emerald-500/10 px-4 py-2"
                            )}
                          >
                            <span
                              className={cn(
                                "text-[10px] font-bold uppercase tracking-[0.2em] text-emerald-400"
                              )}
                            >
                              Governance Safe
                            </span>
                          </div>
                        </div>
                      </div>

                      <div
                        className={cn(
                          "grid grid-cols-2 gap-5 lg:grid-cols-4"
                        )}
                      >
                        {[
                          {
                            label:
                              "Workflow",

                            value:
                              agent.workflow
                          },

                          {
                            label:
                              "Decisions",

                            value:
                              String(
                                agent.decisions
                              )
                          },

                          {
                            label:
                              "Escalations",

                            value:
                              String(
                                agent.escalations
                              )
                          },

                          {
                            label:
                              "Runtime Latency",

                            value:
                              agent.latency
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
                                  "rounded-2xl border border-border bg-card/50 px-5 py-5"
                                )}
                              >
                                <div
                                  className={cn(
                                    "text-xs font-semibold uppercase tracking-[0.2em] text-muted-foreground"
                                  )}
                                >
                                  {
                                    metric.label
                                  }
                                </div>

                                <div
                                  className={cn(
                                    "mt-4 text-lg font-black tracking-tight"
                                  )}
                                >
                                  {
                                    metric.value
                                  }
                                </div>
                              </div>
                            );
                          }
                        )}
                      </div>

                      <div
                        className={cn(
                          "flex flex-col gap-5 border-t border-border pt-6 lg:flex-row lg:items-center lg:justify-between"
                        )}
                      >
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
                            <CheckCircle2
                              className={cn(
                                "h-4 w-4 text-emerald-400"
                              )}
                            />

                            <span
                              className={cn(
                                "text-xs font-semibold text-emerald-400"
                              )}
                            >
                              Audit Preserved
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
                                "text-xs font-semibold text-primary"
                              )}
                            >
                              Deterministic Execution
                            </span>
                          </div>

                          <div
                            className={cn(
                              "flex items-center gap-2 rounded-full border border-border bg-background px-3 py-1.5"
                            )}
                          >
                            <Clock3
                              className={cn(
                                "h-4 w-4 text-muted-foreground"
                              )}
                            />

                            <span
                              className={cn(
                                "text-xs font-semibold text-muted-foreground"
                              )}
                            >
                              Sequential Runtime
                            </span>
                          </div>
                        </div>

                        <Button
                          variant="outline"
                          rightIcon={
                            <ArrowRight className="h-4 w-4" />
                          }
                        >
                          Inspect Agent
                        </Button>
                      </div>
                    </div>
                  </div>
                );
              }
            )}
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
                  Governance Runtime
                </div>

                <h2
                  className={cn(
                    "mt-1 text-2xl font-black tracking-tight"
                  )}
                >
                  Coordination safeguards
                </h2>
              </div>
            </div>

            <div
              className={cn(
                "mt-8 space-y-4"
              )}
            >
              {[
                "ExecutionPolicyEngine validation enforced before orchestration actions",
                "Guardrail escalation workflows synchronized across all agent runtimes",
                "Deterministic message routing preserved through MessageBus governance",
                "Rollback-safe execution checkpoints preserved for recovery orchestration",
                "Structured observability telemetry synchronized for audit-safe execution",
                "Reviewer Agent approval workflows required before deployment promotion"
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
                <Activity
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
                  Agent activity stream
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
                    "Reviewer Agent approved governance synchronization",

                  timestamp:
                    "3 minutes ago"
                },

                {
                  title:
                    "Security Agent completed dependency audit validation",

                  timestamp:
                    "7 minutes ago"
                },

                {
                  title:
                    "Engineer Agent escalated runtime dependency conflict",

                  timestamp:
                    "11 minutes ago"
                },

                {
                  title:
                    "CTO Agent synchronized architecture governance review",

                  timestamp:
                    "18 minutes ago"
                }
              ].map(
                (
                  event
                ) => {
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
                          "space-y-3"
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
                  );
                }
              )}
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}