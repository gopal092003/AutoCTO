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
  GitBranch,
  Layers3,
  PlayCircle,
  ShieldCheck,
  Workflow,
  Wrench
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

interface ProjectWorkflowPageProperties {
  readonly params: Promise<{
    id: string;
  }>;
}

const PROJECTS: Record<
  string,
  {
    readonly id: string;

    readonly name: string;

    readonly workflow: string;

    readonly executionMode: string;
  }
> = {
  "platform-governance":
    {
      id:
        "platform-governance",

      name:
        "Platform Governance Runtime",

      workflow:
        "startup-mvp.yaml",

      executionMode:
        "deterministic-sequential"
    },

  "security-orchestration":
    {
      id:
        "security-orchestration",

      name:
        "Security Orchestration Pipeline",

      workflow:
        "security-audit.yaml",

      executionMode:
        "deterministic-sequential"
    },

  "multi-agent-runtime":
    {
      id:
        "multi-agent-runtime",

      name:
        "Multi-Agent Runtime Executor",

      workflow:
        "fullstack.yaml",

      executionMode:
        "deterministic-sequential"
    }
};

const WORKFLOW_STAGES = [
  {
    id:
      "planning",

    title:
      "Strategic Planning",

    owner:
      "CEO Agent",

    status:
      "COMPLETED",

    description:
      "Roadmap generation, milestone decomposition, governance alignment, and operational feasibility validation.",

    duration:
      "4m 12s"
  },

  {
    id:
      "architecture",

    title:
      "Architecture Governance",

    owner:
      "CTO Agent",

    status:
      "COMPLETED",

    description:
      "Scalability validation, infrastructure orchestration, schema governance, and rollback-safe architecture review.",

    duration:
      "7m 33s"
  },

  {
    id:
      "implementation",

    title:
      "Deterministic Implementation",

    owner:
      "Engineer Agent",

    status:
      "RUNNING",

    description:
      "Type-safe implementation generation, runtime instrumentation, structured logging, and deterministic execution synchronization.",

    duration:
      "12m 48s"
  },

  {
    id:
      "security",

    title:
      "Security Validation",

    owner:
      "Security Agent",

    status:
      "QUEUED",

    description:
      "Static analysis, dependency governance, secret scanning, threat modeling, and compliance validation.",

    duration:
      "--"
  },

  {
    id:
      "deployment",

    title:
      "Deployment Orchestration",

    owner:
      "DevOps Agent",

    status:
      "WAITING",

    description:
      "Infrastructure provisioning, rollback checkpoint preservation, deployment governance, and observability synchronization.",

    duration:
      "--"
  },

  {
    id:
      "review",

    title:
      "Governance Review",

    owner:
      "Reviewer Agent",

    status:
      "PENDING",

    description:
      "Operational approval workflows, audit evidence generation, compliance review, and release governance validation.",

    duration:
      "--"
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
    case "COMPLETED":
      return "success";

    case "RUNNING":
      return "warning";

    case "FAILED":
    case "ESCALATED":
      return "danger";

    default:
      return "outline";
  }
}

export default async function ProjectWorkflowPage({
  params
}: ProjectWorkflowPageProperties):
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
                Workflow Runtime Active
              </Badge>

              <Badge variant="outline">
                Sequential Execution
              </Badge>

              <Badge variant="terminal">
                Audit Safe
              </Badge>
            </div>

            <div>
              <h1
                className={cn(
                  "text-4xl font-black tracking-tight"
                )}
              >
                Deterministic workflow orchestration
              </h1>

              <p
                className={cn(
                  "mt-4 text-sm leading-9 text-muted-foreground sm:text-base"
                )}
              >
                Coordinate governance-aware autonomous
                execution, operational escalation
                handling, rollback-safe deployment
                orchestration, structured observability,
                audit traceability, and deterministic
                multi-agent workflow execution for{" "}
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
                  "Workflow",

                value:
                  project.workflow,

                icon:
                  Workflow
              },

              {
                label:
                  "Execution Mode",

                value:
                  "SEQ",

                icon:
                  Layers3
              },

              {
                label:
                  "Stages",

                value:
                  "6",

                icon:
                  Activity
              },

              {
                label:
                  "Runtime State",

                value:
                  "LIVE",

                icon:
                  PlayCircle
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
                        "mt-4 text-lg font-black tracking-tight"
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
                  Workflow Stages
                </Badge>

                <Badge variant="success">
                  Deterministic Runtime
                </Badge>
              </div>

              <div>
                <h2
                  className={cn(
                    "text-3xl font-black tracking-tight"
                  )}
                >
                  Sequential orchestration pipeline
                </h2>

                <p
                  className={cn(
                    "mt-2 max-w-4xl text-sm leading-8 text-muted-foreground"
                  )}
                >
                  Enterprise-safe orchestration workflow
                  integrating policy validation,
                  governance checkpoints, escalation-safe
                  execution, rollback compatibility,
                  structured observability, and immutable
                  audit evidence preservation.
                </p>
              </div>
            </div>

            <Link
              href={`/projects/${project.id}/deploy`}
            >
              <Button
                rightIcon={
                  <ArrowRight className="h-4 w-4" />
                }
              >
                Deployment Runtime
              </Button>
            </Link>
          </div>

          <div
            className={cn(
              "relative mt-10 space-y-8 before:absolute before:left-[35px] before:top-0 before:h-full before:w-px before:bg-border"
            )}
          >
            {WORKFLOW_STAGES.map(
              (
                stage,
                index
              ) => {
                return (
                  <div
                    key={
                      stage.id
                    }
                    className={cn(
                      "relative flex gap-6"
                    )}
                  >
                    <div
                      className={cn(
                        "relative z-10 flex h-[70px] w-[70px] shrink-0 items-center justify-center rounded-[28px] border",
                        stage.status ===
                          "COMPLETED"
                          ? "border-emerald-500/20 bg-emerald-500/10"
                          : stage.status ===
                              "RUNNING"
                            ? "border-amber-500/20 bg-amber-500/10"
                            : "border-border bg-background"
                      )}
                    >
                      <span
                        className={cn(
                          "text-lg font-black tracking-tight",
                          stage.status ===
                            "COMPLETED"
                            ? "text-emerald-400"
                            : stage.status ===
                                "RUNNING"
                              ? "text-amber-400"
                              : "text-muted-foreground"
                        )}
                      >
                        {index + 1}
                      </span>
                    </div>

                    <div
                      className={cn(
                        "flex-1 rounded-[32px] border border-border bg-background/50 p-7"
                      )}
                    >
                      <div
                        className={cn(
                          "flex flex-col gap-6 xl:flex-row xl:items-start xl:justify-between"
                        )}
                      >
                        <div
                          className={cn(
                            "space-y-4"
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
                                stage.title
                              }
                            </div>

                            <Badge
                              variant={getStatusVariant(
                                stage.status
                              )}
                            >
                              {
                                stage.status
                              }
                            </Badge>
                          </div>

                          <div
                            className={cn(
                              "flex flex-wrap items-center gap-3"
                            )}
                          >
                            <div
                              className={cn(
                                "rounded-full border border-primary/20 bg-primary/10 px-3 py-1.5"
                              )}
                            >
                              <span
                                className={cn(
                                  "text-[10px] font-bold uppercase tracking-[0.2em] text-primary"
                                )}
                              >
                                {
                                  stage.owner
                                }
                              </span>
                            </div>

                            <div
                              className={cn(
                                "rounded-full border border-border bg-background px-3 py-1.5"
                              )}
                            >
                              <span
                                className={cn(
                                  "text-[10px] font-bold uppercase tracking-[0.2em] text-muted-foreground"
                                )}
                              >
                                {
                                  stage.duration
                                }
                              </span>
                            </div>
                          </div>

                          <p
                            className={cn(
                              "max-w-4xl text-sm leading-8 text-muted-foreground"
                            )}
                          >
                            {
                              stage.description
                            }
                          </p>
                        </div>

                        <div
                          className={cn(
                            "flex flex-col gap-3"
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
                              Governance Validated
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
                              Audit Preserved
                            </span>
                          </div>
                        </div>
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
                "ExecutionPolicyEngine validation enforced before runtime progression",
                "Guardrail escalation workflows synchronized across orchestration stages",
                "Rollback checkpoints preserved before infrastructure mutation",
                "Deterministic sequential execution preserved for audit-safe workflows",
                "Structured observability telemetry synchronized through execution lifecycle",
                "Reviewer Agent governance approval required before deployment promotion"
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
                  Execution activity stream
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
                    "Engineer Agent synchronized deterministic implementation runtime",

                  timestamp:
                    "2 minutes ago"
                },

                {
                  title:
                    "Rollback checkpoint preserved before deployment orchestration",

                  timestamp:
                    "7 minutes ago"
                },

                {
                  title:
                    "Security governance validation queued for execution",

                  timestamp:
                    "11 minutes ago"
                },

                {
                  title:
                    "Reviewer Agent awaiting operational release approval",

                  timestamp:
                    "16 minutes ago"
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
                <Wrench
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
                  Workflow Controls
                </div>

                <h2
                  className={cn(
                    "mt-1 text-2xl font-black tracking-tight"
                  )}
                >
                  Runtime operations
                </h2>
              </div>
            </div>

            <div
              className={cn(
                "mt-8 flex flex-col gap-4"
              )}
            >
              <Button
                leftIcon={
                  <PlayCircle className="h-5 w-5" />
                }
              >
                Resume Workflow
              </Button>

              <Button
                variant="outline"
                leftIcon={
                  <GitBranch className="h-5 w-5" />
                }
              >
                Create Rollback Snapshot
              </Button>

              <Button
                variant="outline"
                leftIcon={
                  <AlertTriangle className="h-5 w-5" />
                }
              >
                Escalate Runtime Issue
              </Button>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}