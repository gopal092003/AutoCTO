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

const PLATFORM_METRICS = [
  {
    label:
      "Active Projects",

    value:
      "12",

    description:
      "Governance-tracked orchestration initiatives",

    icon:
      FolderKanban
  },

  {
    label:
      "Operational Agents",

    value:
      "6",

    description:
      "Deterministic multi-agent execution runtime",

    icon:
      Bot
  },

  {
    label:
      "Workflow Executions",

    value:
      "24",

    description:
      "Sequential orchestration pipelines validated",

    icon:
      Workflow
  },

  {
    label:
      "Audit Evidence Records",

    value:
      "504+",

    description:
      "Immutable governance traceability artifacts",

    icon:
      ShieldCheck
  }
];

const ACTIVE_WORKFLOWS = [
  {
    name:
      "startup-mvp.yaml",

    status:
      "RUNNING",

    owner:
      "CEO + CTO Agents",

    progress:
      "68%",

    escalation:
      false
  },

  {
    name:
      "security-audit.yaml",

    status:
      "REVIEW",

    owner:
      "Security Agent",

    progress:
      "92%",

    escalation:
      false
  },

  {
    name:
      "fullstack.yaml",

    status:
      "ESCALATED",

    owner:
      "Engineer Agent",

    progress:
      "47%",

    escalation:
      true
  }
];

const AGENT_STATUS = [
  {
    name:
      "CEO Agent",

    state:
      "ACTIVE",

    detail:
      "Roadmap orchestration in progress"
  },

  {
    name:
      "CTO Agent",

    state:
      "VALIDATED",

    detail:
      "Architecture governance synchronized"
  },

  {
    name:
      "Engineer Agent",

    state:
      "RUNNING",

    detail:
      "Deterministic implementation generation"
  },

  {
    name:
      "Security Agent",

    state:
      "SECURE",

    detail:
      "Static analysis and compliance review"
  },

  {
    name:
      "DevOps Agent",

    state:
      "READY",

    detail:
      "Rollback-safe deployment coordination"
  },

  {
    name:
      "Reviewer Agent",

    state:
      "APPROVED",

    detail:
      "Governance validation synchronized"
  }
];

const EXECUTION_EVENTS = [
  {
    title:
      "ExecutionPolicyEngine validation completed",

    severity:
      "INFO",

    timestamp:
      "2 minutes ago"
  },

  {
    title:
      "Reviewer Agent generated release governance report",

    severity:
      "SUCCESS",

    timestamp:
      "7 minutes ago"
  },

  {
    title:
      "Workflow escalation triggered for dependency conflict",

    severity:
      "WARNING",

    timestamp:
      "11 minutes ago"
  },

  {
    title:
      "Rollback checkpoint snapshot preserved",

    severity:
      "INFO",

    timestamp:
      "18 minutes ago"
  }
];

function getSeverityStyles(
  severity: string
): string {
  switch (severity) {
    case "SUCCESS":
      return "border-emerald-500/20 bg-emerald-500/10 text-emerald-400";

    case "WARNING":
      return "border-amber-500/20 bg-amber-500/10 text-amber-400";

    default:
      return "border-primary/20 bg-primary/10 text-primary";
  }
}

export default function DashboardPage():
  React.ReactElement {
  return (
    <div
      className={cn(
        "flex flex-col gap-8"
      )}
    >
      <section
        className={cn(
          "grid grid-cols-1 gap-6 xl:grid-cols-4"
        )}
      >
        {PLATFORM_METRICS.map(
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
                  "rounded-[32px] border border-border bg-card/60 p-6 backdrop-blur-sm"
                )}
              >
                <div
                  className={cn(
                    "flex items-start justify-between gap-4"
                  )}
                >
                  <div
                    className={cn(
                      "flex h-14 w-14 items-center justify-center rounded-2xl border border-primary/20 bg-primary/10"
                    )}
                  >
                    <Icon
                      className={cn(
                        "h-7 w-7 text-primary"
                      )}
                    />
                  </div>

                  <Badge variant="success">
                    Active
                  </Badge>
                </div>

                <div
                  className={cn(
                    "mt-8 space-y-3"
                  )}
                >
                  <div
                    className={cn(
                      "text-4xl font-black tracking-tight"
                    )}
                  >
                    {
                      metric.value
                    }
                  </div>

                  <div
                    className={cn(
                      "space-y-1"
                    )}
                  >
                    <div
                      className={cn(
                        "text-lg font-semibold tracking-tight"
                      )}
                    >
                      {
                        metric.label
                      }
                    </div>

                    <p
                      className={cn(
                        "text-sm leading-7 text-muted-foreground"
                      )}
                    >
                      {
                        metric.description
                      }
                    </p>
                  </div>
                </div>
              </div>
            );
          }
        )}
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
                  Active Workflows
                </Badge>

                <Badge variant="success">
                  Governance Validated
                </Badge>
              </div>

              <div>
                <h2
                  className={cn(
                    "text-3xl font-black tracking-tight"
                  )}
                >
                  Deterministic orchestration execution
                </h2>

                <p
                  className={cn(
                    "mt-2 max-w-3xl text-sm leading-8 text-muted-foreground"
                  )}
                >
                  Monitor sequential workflow execution,
                  escalation handling, governance review,
                  rollback checkpoints, and operational
                  orchestration safety controls.
                </p>
              </div>
            </div>

            <Link
              href="/projects"
            >
              <Button
                rightIcon={
                  <ArrowRight className="h-4 w-4" />
                }
              >
                Open Projects
              </Button>
            </Link>
          </div>

          <div
            className={cn(
              "mt-8 space-y-5"
            )}
          >
            {ACTIVE_WORKFLOWS.map(
              (
                workflow
              ) => {
                return (
                  <div
                    key={
                      workflow.name
                    }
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
                            "flex flex-wrap items-center gap-3"
                          )}
                        >
                          <div
                            className={cn(
                              "text-xl font-semibold tracking-tight"
                            )}
                          >
                            {
                              workflow.name
                            }
                          </div>

                          <Badge
                            variant={
                              workflow.escalation
                                ? "warning"
                                : "success"
                            }
                          >
                            {
                              workflow.status
                            }
                          </Badge>
                        </div>

                        <div
                          className={cn(
                            "text-sm leading-7 text-muted-foreground"
                          )}
                        >
                          Coordinated by{" "}
                          <span
                            className={cn(
                              "font-medium text-foreground"
                            )}
                          >
                            {
                              workflow.owner
                            }
                          </span>
                        </div>
                      </div>

                      <div
                        className={cn(
                          "flex items-center gap-6"
                        )}
                      >
                        <div
                          className={cn(
                            "text-right"
                          )}
                        >
                          <div
                            className={cn(
                              "text-xs font-semibold uppercase tracking-[0.2em] text-muted-foreground"
                            )}
                          >
                            Progress
                          </div>

                          <div
                            className={cn(
                              "mt-1 text-2xl font-black tracking-tight"
                            )}
                          >
                            {
                              workflow.progress
                            }
                          </div>
                        </div>

                        <div
                          className={cn(
                            "h-16 w-px bg-border"
                          )}
                        />

                        <Link
                          href="/projects/demo/workflow"
                        >
                          <Button
                            variant="outline"
                            rightIcon={
                              <ArrowRight className="h-4 w-4" />
                            }
                          >
                            Inspect
                          </Button>
                        </Link>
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
                <Bot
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
                  Agent Runtime
                </div>

                <h2
                  className={cn(
                    "mt-1 text-2xl font-black tracking-tight"
                  )}
                >
                  Coordinated execution
                </h2>
              </div>
            </div>

            <div
              className={cn(
                "mt-8 space-y-4"
              )}
            >
              {AGENT_STATUS.map(
                (
                  agent
                ) => {
                  return (
                    <div
                      key={
                        agent.name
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
                            "space-y-1"
                          )}
                        >
                          <div
                            className={cn(
                              "font-semibold"
                            )}
                          >
                            {
                              agent.name
                            }
                          </div>

                          <div
                            className={cn(
                              "text-sm leading-7 text-muted-foreground"
                            )}
                          >
                            {
                              agent.detail
                            }
                          </div>
                        </div>

                        <div
                          className={cn(
                            "rounded-full border border-emerald-500/20 bg-emerald-500/10 px-3 py-1"
                          )}
                        >
                          <span
                            className={cn(
                              "text-[10px] font-bold uppercase tracking-[0.2em] text-emerald-400"
                            )}
                          >
                            {
                              agent.state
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
                  Execution Timeline
                </div>

                <h2
                  className={cn(
                    "mt-1 text-2xl font-black tracking-tight"
                  )}
                >
                  Runtime audit events
                </h2>
              </div>
            </div>

            <div
              className={cn(
                "mt-8 space-y-4"
              )}
            >
              {EXECUTION_EVENTS.map(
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
                          "flex items-start gap-4"
                        )}
                      >
                        <div
                          className={cn(
                            "mt-1 flex h-10 w-10 shrink-0 items-center justify-center rounded-2xl border",
                            getSeverityStyles(
                              event.severity
                            )
                          )}
                        >
                          {event.severity ===
                          "WARNING" ? (
                            <AlertTriangle className="h-5 w-5" />
                          ) : (
                            <CheckCircle2 className="h-5 w-5" />
                          )}
                        </div>

                        <div
                          className={cn(
                            "min-w-0 flex-1 space-y-2"
                          )}
                        >
                          <div
                            className={cn(
                              "text-sm font-semibold leading-7"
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
                            <Clock3 className="h-3.5 w-3.5" />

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
              "max-w-4xl space-y-4"
            )}
          >
            <div
              className={cn(
                "flex items-center gap-3"
              )}
            >
              <Badge variant="success">
                Operationally Stable
              </Badge>

              <Badge variant="outline">
                Escalation Safe
              </Badge>
            </div>

            <div>
              <h2
                className={cn(
                  "text-3xl font-black tracking-tight"
                )}
              >
                Enterprise-safe autonomous delivery
              </h2>

              <p
                className={cn(
                  "mt-3 text-sm leading-8 text-muted-foreground"
                )}
              >
                AutoCTO coordinates architecture
                planning, implementation generation,
                security validation, deployment
                orchestration, and governance review
                through deterministic operational
                workflows designed for enterprise-grade
                auditability and resilience.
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
                  "Rollback Ready",

                value:
                  "100%"
              },

              {
                label:
                  "Policy Validation",

                value:
                  "PASSED"
              },

              {
                label:
                  "Deployment Traceability",

                value:
                  "ACTIVE"
              },

              {
                label:
                  "Audit Integrity",

                value:
                  "PRESERVED"
              }
            ].map(
              (
                item
              ) => {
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
                        "text-lg font-black tracking-tight"
                      )}
                    >
                      {
                        item.value
                      }
                    </div>

                    <div
                      className={cn(
                        "mt-2 text-[10px] font-semibold uppercase tracking-[0.2em] text-muted-foreground"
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
          "grid grid-cols-1 gap-6 xl:grid-cols-3"
        )}
      >
        <div
          className={cn(
            "rounded-[32px] border border-border bg-card/60 p-7 backdrop-blur-sm xl:col-span-2"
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
              <GitBranch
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
                Execution Governance
              </div>

              <h2
                className={cn(
                  "mt-1 text-2xl font-black tracking-tight"
                )}
              >
                Structured operational safeguards
              </h2>
            </div>
          </div>

          <div
            className={cn(
              "mt-8 grid grid-cols-1 gap-5 lg:grid-cols-2"
            )}
          >
            {[
              "ExecutionPolicyEngine validation enforced before runtime actions",
              "GuardrailEngine escalation handling synchronized",
              "Deterministic sequential orchestration maintained",
              "Rollback-safe deployment checkpoints preserved",
              "Reviewer Agent governance approval required",
              "Operational audit evidence immutable and traceable"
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
                        "mt-1 flex h-9 w-9 shrink-0 items-center justify-center rounded-2xl border border-primary/20 bg-primary/10"
                      )}
                    >
                      <CheckCircle2
                        className={cn(
                          "h-4 w-4 text-primary"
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
            "rounded-[32px] border border-border bg-card/60 p-7 backdrop-blur-sm"
          )}
        >
          <div
            className={cn(
              "space-y-4"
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
                Compliance State
              </div>

              <h2
                className={cn(
                  "mt-2 text-2xl font-black tracking-tight"
                )}
              >
                Runtime governance validated
              </h2>
            </div>

            <p
              className={cn(
                "text-sm leading-8 text-muted-foreground"
              )}
            >
              All operational execution paths remain
              synchronized with enterprise governance
              controls, audit retention policies,
              security review requirements, and
              rollback-compatible deployment
              orchestration safeguards.
            </p>
          </div>

          <div
            className={cn(
              "mt-8 space-y-4"
            )}
          >
            {[
              "SOC2-ready audit retention",
              "Policy-as-code enforcement",
              "Deterministic execution tracing",
              "Structured escalation workflows"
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
                      "flex items-center gap-3 rounded-2xl border border-border bg-background/50 px-4 py-4"
                    )}
                  >
                    <div
                      className={cn(
                        "h-2.5 w-2.5 rounded-full bg-emerald-400"
                      )}
                    />

                    <div
                      className={cn(
                        "text-sm font-medium"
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
      </section>
    </div>
  );
}