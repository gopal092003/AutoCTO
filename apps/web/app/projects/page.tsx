import Link from "next/link";

import {
  Activity,
  AlertTriangle,
  ArrowRight,
  Bot,
  CheckCircle2,
  Clock3,
  FolderKanban,
  GitBranch,
  Globe,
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

const PROJECTS = [
  {
    id:
      "platform-governance",

    name:
      "Platform Governance Runtime",

    description:
      "Enterprise orchestration governance platform coordinating deterministic execution, audit evidence preservation, escalation workflows, and policy-safe operational delivery.",

    status:
      "ACTIVE",

    workflows:
      12,

    agents:
      6,

    auditEvents:
      184,

    risk:
      "LOW",

    environment:
      "staging"
  },

  {
    id:
      "security-orchestration",

    name:
      "Security Orchestration Pipeline",

    description:
      "Security-first autonomous remediation and compliance validation workflows with deterministic escalation handling and rollback-safe deployment orchestration.",

    status:
      "REVIEW",

    workflows:
      7,

    agents:
      4,

    auditEvents:
      142,

    risk:
      "MEDIUM",

    environment:
      "production"
  },

  {
    id:
      "multi-agent-runtime",

    name:
      "Multi-Agent Runtime Executor",

    description:
      "Sequential orchestration runtime integrating governance-aware planning, observability synchronization, execution traceability, and operational resilience controls.",

    status:
      "ESCALATED",

    workflows:
      5,

    agents:
      6,

    auditEvents:
      178,

    risk:
      "HIGH",

    environment:
      "development"
  }
];

const EXECUTION_SUMMARY = [
  {
    label:
      "Managed Projects",

    value:
      "12",

    icon:
      FolderKanban
  },

  {
    label:
      "Operational Workflows",

    value:
      "24",

    icon:
      Workflow
  },

  {
    label:
      "Governance Agents",

    value:
      "6",

    icon:
      Bot
  },

  {
    label:
      "Audit Records",

    value:
      "504+",

    icon:
      ShieldCheck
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
      return "success";

    case "ESCALATED":
      return "danger";

    case "REVIEW":
      return "warning";

    default:
      return "outline";
  }
}

function getRiskStyles(
  risk: string
): string {
  switch (risk) {
    case "HIGH":
      return "border-destructive/20 bg-destructive/10 text-destructive";

    case "MEDIUM":
      return "border-amber-500/20 bg-amber-500/10 text-amber-400";

    default:
      return "border-emerald-500/20 bg-emerald-500/10 text-emerald-400";
  }
}

export default function ProjectsPage():
  React.ReactElement {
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
              "max-w-4xl space-y-5"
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
                Projects Workspace
              </Badge>

              <Badge variant="terminal">
                Deterministic Runtime
              </Badge>
            </div>

            <div>
              <h1
                className={cn(
                  "text-4xl font-black tracking-tight"
                )}
              >
                Enterprise orchestration projects
              </h1>

              <p
                className={cn(
                  "mt-4 text-sm leading-8 text-muted-foreground sm:text-base"
                )}
              >
                Coordinate autonomous SDLC delivery,
                deterministic workflow execution,
                governance review pipelines, audit
                traceability, security validation,
                rollback-safe deployments, and
                operational escalation handling across
                enterprise runtime projects.
              </p>
            </div>
          </div>

          <div
            className={cn(
              "grid grid-cols-2 gap-4 sm:grid-cols-4"
            )}
          >
            {EXECUTION_SUMMARY.map(
              (
                item
              ) => {
                const Icon =
                  item.icon;

                return (
                  <div
                    key={
                      item.label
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
                        item.value
                      }
                    </div>

                    <div
                      className={cn(
                        "mt-1 text-[10px] font-semibold uppercase tracking-[0.2em] text-muted-foreground"
                      )}
                    >
                      {
                        item.label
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
          "grid grid-cols-1 gap-8 xl:grid-cols-[1.2fr_0.8fr]"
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
                  Managed Projects
                </Badge>

                <Badge variant="success">
                  Audit Preserved
                </Badge>
              </div>

              <div>
                <h2
                  className={cn(
                    "text-3xl font-black tracking-tight"
                  )}
                >
                  Deterministic orchestration initiatives
                </h2>

                <p
                  className={cn(
                    "mt-2 max-w-3xl text-sm leading-8 text-muted-foreground"
                  )}
                >
                  Govern architecture planning,
                  implementation delivery, security
                  review, deployment coordination,
                  observability synchronization, and
                  release governance through structured
                  operational workflows.
                </p>
              </div>
            </div>

            <Button
              rightIcon={
                <ArrowRight className="h-4 w-4" />
              }
            >
              Create Project
            </Button>
          </div>

          <div
            className={cn(
              "mt-8 space-y-6"
            )}
          >
            {PROJECTS.map(
              (
                project
              ) => {
                return (
                  <div
                    key={
                      project.id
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
                          "flex flex-col gap-5 xl:flex-row xl:items-start xl:justify-between"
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
                                project.name
                              }
                            </div>

                            <Badge
                              variant={getStatusVariant(
                                project.status
                              )}
                            >
                              {
                                project.status
                              }
                            </Badge>
                          </div>

                          <p
                            className={cn(
                              "max-w-4xl text-sm leading-8 text-muted-foreground"
                            )}
                          >
                            {
                              project.description
                            }
                          </p>
                        </div>

                        <div
                          className={cn(
                            "flex flex-wrap items-center gap-3"
                          )}
                        >
                          <div
                            className={cn(
                              "rounded-full border px-3 py-1.5",
                              getRiskStyles(
                                project.risk
                              )
                            )}
                          >
                            <span
                              className={cn(
                                "text-[10px] font-bold uppercase tracking-[0.2em]"
                              )}
                            >
                              {
                                project.risk
                              }{" "}
                              Risk
                            </span>
                          </div>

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
                                project.environment
                              }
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
                              Globe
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
                                  "rounded-2xl border border-border bg-card/50 px-5 py-5"
                                )}
                              >
                                <div
                                  className={cn(
                                    "flex items-center justify-between gap-3"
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

                                  <Icon
                                    className={cn(
                                      "h-4 w-4 text-primary"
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
                              Governance Validated
                            </span>
                          </div>

                          <div
                            className={cn(
                              "flex items-center gap-2 rounded-full border border-primary/20 bg-primary/10 px-3 py-1.5"
                            )}
                          >
                            <GitBranch
                              className={cn(
                                "h-4 w-4 text-primary"
                              )}
                            />

                            <span
                              className={cn(
                                "text-xs font-semibold text-primary"
                              )}
                            >
                              Rollback Compatible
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

                        <div
                          className={cn(
                            "flex flex-wrap items-center gap-3"
                          )}
                        >
                          <Link
                            href={`/projects/${project.id}/audit`}
                          >
                            <Button
                              variant="outline"
                            >
                              Audit Logs
                            </Button>
                          </Link>

                          <Link
                            href={`/projects/${project.id}`}
                          >
                            <Button
                              rightIcon={
                                <ArrowRight className="h-4 w-4" />
                              }
                            >
                              Open Project
                            </Button>
                          </Link>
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
                "ExecutionPolicyEngine validation enforced",
                "Guardrail escalation workflows synchronized",
                "Immutable audit evidence preservation active",
                "Rollback-safe deployment checkpoints available",
                "Security-first orchestration validation enabled",
                "Reviewer Agent approval workflows required"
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
                  Escalation Monitoring
                </div>

                <h2
                  className={cn(
                    "mt-1 text-2xl font-black tracking-tight"
                  )}
                >
                  Runtime operational review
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
                    "Dependency governance conflict",

                  severity:
                    "HIGH"
                },

                {
                  title:
                    "Security compliance review pending",

                  severity:
                    "MEDIUM"
                },

                {
                  title:
                    "Rollback checkpoint validation complete",

                  severity:
                    "LOW"
                }
              ].map(
                (
                  item
                ) => {
                  return (
                    <div
                      key={
                        item.title
                      }
                      className={cn(
                        "rounded-2xl border border-border bg-background/50 p-5"
                      )}
                    >
                      <div
                        className={cn(
                          "flex items-start justify-between gap-4"
                        )}
                      >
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
                              item.title
                            }
                          </div>

                          <div
                            className={cn(
                              "text-sm text-muted-foreground"
                            )}
                          >
                            Governance escalation workflow
                            synchronized
                          </div>
                        </div>

                        <div
                          className={cn(
                            "rounded-full border px-3 py-1",
                            getRiskStyles(
                              item.severity
                            )
                          )}
                        >
                          <span
                            className={cn(
                              "text-[10px] font-bold uppercase tracking-[0.2em]"
                            )}
                          >
                            {
                              item.severity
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
      </section>
    </div>
  );
}