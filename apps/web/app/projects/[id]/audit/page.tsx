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
  FileSearch,
  Filter,
  GitBranch,
  LockKeyhole,
  ScrollText,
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

interface ProjectAuditPageProperties {
  readonly params: Promise<{
    id: string;
  }>;
}

const PROJECTS: Record<
  string,
  {
    readonly id: string;

    readonly name: string;

    readonly auditRetention: string;

    readonly complianceState: string;
  }
> = {
  "platform-governance":
    {
      id:
        "platform-governance",

      name:
        "Platform Governance Runtime",

      auditRetention:
        "365 Days",

      complianceState:
        "VALIDATED"
    },

  "security-orchestration":
    {
      id:
        "security-orchestration",

      name:
        "Security Orchestration Pipeline",

      auditRetention:
        "730 Days",

      complianceState:
        "UNDER_REVIEW"
    },

  "multi-agent-runtime":
    {
      id:
        "multi-agent-runtime",

      name:
        "Multi-Agent Runtime Executor",

      auditRetention:
        "180 Days",

      complianceState:
        "ESCALATED"
    }
};

const AUDIT_EVENTS = [
  {
    id:
      "evt-001",

    category:
      "POLICY_VALIDATION",

    title:
      "ExecutionPolicyEngine validation completed",

    description:
      "Governance-aware runtime validation completed successfully before deterministic orchestration progression.",

    actor:
      "Reviewer Agent",

    severity:
      "INFO",

    timestamp:
      "2026-05-25T08:14:12Z",

    evidence:
      "execution_policy_snapshot.json"
  },

  {
    id:
      "evt-002",

    category:
      "WORKFLOW_RUNTIME",

    title:
      "Deterministic workflow execution checkpoint preserved",

    description:
      "Rollback-safe orchestration snapshot persisted for sequential workflow recovery validation.",

    actor:
      "DevOps Agent",

    severity:
      "SUCCESS",

    timestamp:
      "2026-05-25T08:19:48Z",

    evidence:
      "rollback_snapshot_24.tar.gz"
  },

  {
    id:
      "evt-003",

    category:
      "SECURITY_REVIEW",

    title:
      "Dependency provenance review escalated",

    description:
      "Security governance escalation triggered due to unresolved dependency provenance verification.",

    actor:
      "Security Agent",

    severity:
      "WARNING",

    timestamp:
      "2026-05-25T08:27:30Z",

    evidence:
      "dependency_governance_report.md"
  },

  {
    id:
      "evt-004",

    category:
      "RELEASE_APPROVAL",

    title:
      "Reviewer Agent generated operational approval report",

    description:
      "Operational release governance report synchronized with audit-safe evidence preservation workflows.",

    actor:
      "Reviewer Agent",

    severity:
      "SUCCESS",

    timestamp:
      "2026-05-25T08:31:11Z",

    evidence:
      "release_governance_report.html"
  }
];

function getSeverityVariant(
  severity: string
):
  | "success"
  | "warning"
  | "danger"
  | "outline" {
  switch (severity) {
    case "SUCCESS":
      return "success";

    case "WARNING":
      return "warning";

    case "CRITICAL":
      return "danger";

    default:
      return "outline";
  }
}

export default async function ProjectAuditPage({
  params
}: ProjectAuditPageProperties):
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
                Audit Logging Active
              </Badge>

              <Badge variant="outline">
                Evidence Preserved
              </Badge>

              <Badge variant="terminal">
                Governance Safe
              </Badge>
            </div>

            <div>
              <h1
                className={cn(
                  "text-4xl font-black tracking-tight"
                )}
              >
                Audit evidence and governance timeline
              </h1>

              <p
                className={cn(
                  "mt-4 text-sm leading-9 text-muted-foreground sm:text-base"
                )}
              >
                Review immutable execution logs,
                governance validation records,
                operational escalation events,
                rollback checkpoints, deployment
                traceability, structured observability,
                and compliance-aware audit evidence for{" "}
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
                  "Audit Events",

                value:
                  "504+",

                icon:
                  ScrollText
              },

              {
                label:
                  "Retention",

                value:
                  project.auditRetention,

                icon:
                  LockKeyhole
              },

              {
                label:
                  "Evidence Files",

                value:
                  "142",

                icon:
                  FileSearch
              },

              {
                label:
                  "Compliance",

                value:
                  project.complianceState,

                icon:
                  ShieldCheck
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
                  Audit Timeline
                </Badge>

                <Badge variant="success">
                  Immutable Records
                </Badge>
              </div>

              <div>
                <h2
                  className={cn(
                    "text-3xl font-black tracking-tight"
                  )}
                >
                  Governance event stream
                </h2>

                <p
                  className={cn(
                    "mt-2 max-w-4xl text-sm leading-8 text-muted-foreground"
                  )}
                >
                  Structured operational audit timeline
                  preserving governance decisions,
                  deterministic workflow execution,
                  security escalations, rollback
                  checkpoints, deployment traceability,
                  and compliance-aware orchestration
                  evidence.
                </p>
              </div>
            </div>

            <div
              className={cn(
                "flex flex-wrap items-center gap-3"
              )}
            >
              <Button
                variant="outline"
                leftIcon={
                  <Filter className="h-4 w-4" />
                }
              >
                Filter Logs
              </Button>

              <Link
                href={`/projects/${project.id}/workflow`}
              >
                <Button
                  rightIcon={
                    <ArrowRight className="h-4 w-4" />
                  }
                >
                  Workflow Runtime
                </Button>
              </Link>
            </div>
          </div>

          <div
            className={cn(
              "relative mt-10 space-y-8 before:absolute before:left-[35px] before:top-0 before:h-full before:w-px before:bg-border"
            )}
          >
            {AUDIT_EVENTS.map(
              (
                event,
                index
              ) => {
                return (
                  <div
                    key={
                      event.id
                    }
                    className={cn(
                      "relative flex gap-6"
                    )}
                  >
                    <div
                      className={cn(
                        "relative z-10 flex h-[70px] w-[70px] shrink-0 items-center justify-center rounded-[28px] border",
                        event.severity ===
                          "SUCCESS"
                          ? "border-emerald-500/20 bg-emerald-500/10"
                          : event.severity ===
                              "WARNING"
                            ? "border-amber-500/20 bg-amber-500/10"
                            : "border-primary/20 bg-primary/10"
                      )}
                    >
                      <span
                        className={cn(
                          "text-lg font-black tracking-tight",
                          event.severity ===
                            "SUCCESS"
                            ? "text-emerald-400"
                            : event.severity ===
                                "WARNING"
                              ? "text-amber-400"
                              : "text-primary"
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
                          "flex flex-col gap-6"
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
                                  event.title
                                }
                              </div>

                              <Badge
                                variant={getSeverityVariant(
                                  event.severity
                                )}
                              >
                                {
                                  event.severity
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
                                    event.category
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
                                    event.actor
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
                                event.description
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
                                Traceable
                              </span>
                            </div>
                          </div>
                        </div>

                        <div
                          className={cn(
                            "flex flex-col gap-5 border-t border-border pt-6 lg:flex-row lg:items-center lg:justify-between"
                          )}
                        >
                          <div
                            className={cn(
                              "flex flex-wrap items-center gap-4 text-xs text-muted-foreground"
                            )}
                          >
                            <div
                              className={cn(
                                "flex items-center gap-2"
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

                            <div
                              className={cn(
                                "flex items-center gap-2"
                              )}
                            >
                              <FileSearch
                                className={cn(
                                  "h-3.5 w-3.5"
                                )}
                              />

                              {
                                event.evidence
                              }
                            </div>
                          </div>

                          <Button
                            variant="outline"
                            rightIcon={
                              <ArrowRight className="h-4 w-4" />
                            }
                          >
                            Inspect Evidence
                          </Button>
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
                  Audit Governance
                </div>

                <h2
                  className={cn(
                    "mt-1 text-2xl font-black tracking-tight"
                  )}
                >
                  Compliance safeguards
                </h2>
              </div>
            </div>

            <div
              className={cn(
                "mt-8 space-y-4"
              )}
            >
              {[
                "Immutable audit evidence retention enforced across orchestration runtime",
                "Execution traceability synchronized through deterministic workflow checkpoints",
                "Security escalation records preserved for governance review validation",
                "Rollback-safe deployment snapshots retained for operational recovery",
                "Reviewer Agent approval workflows preserved for compliance traceability",
                "Structured observability telemetry synchronized for enterprise governance"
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
                  Runtime Summary
                </div>

                <h2
                  className={cn(
                    "mt-1 text-2xl font-black tracking-tight"
                  )}
                >
                  Operational traceability
                </h2>
              </div>
            </div>

            <div
              className={cn(
                "mt-8 grid grid-cols-1 gap-5"
              )}
            >
              {[
                {
                  label:
                    "Execution Decisions",

                  value:
                    "1,482"
                },

                {
                  label:
                    "Rollback Snapshots",

                  value:
                    "24"
                },

                {
                  label:
                    "Governance Escalations",

                  value:
                    "7"
                },

                {
                  label:
                    "Compliance Reports",

                  value:
                    "42"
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
                        "rounded-2xl border border-border bg-background/50 px-5 py-5"
                      )}
                    >
                      <div
                        className={cn(
                          "flex items-center justify-between gap-4"
                        )}
                      >
                        <div
                          className={cn(
                            "text-xs font-semibold uppercase tracking-[0.2em] text-muted-foreground"
                          )}
                        >
                          {
                            item.label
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
                  Audit Operations
                </div>

                <h2
                  className={cn(
                    "mt-1 text-2xl font-black tracking-tight"
                  )}
                >
                  Governance actions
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
                  <ScrollText className="h-5 w-5" />
                }
              >
                Generate Audit Report
              </Button>

              <Button
                variant="outline"
                leftIcon={
                  <GitBranch className="h-5 w-5" />
                }
              >
                Export Evidence Snapshot
              </Button>

              <Button
                variant="outline"
                leftIcon={
                  <AlertTriangle className="h-5 w-5" />
                }
              >
                Escalate Compliance Issue
              </Button>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}