import Link from "next/link";

import {
  notFound
} from "next/navigation";

import {
  Activity,
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  Clock3,
  Cloud,
  GitBranch,
  Globe,
  Layers3,
  PlayCircle,
  Rocket,
  Server,
  ShieldCheck,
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

interface ProjectDeployPageProperties {
  readonly params: Promise<{
    id: string;
  }>;
}

const PROJECTS: Record<
  string,
  {
    readonly id: string;

    readonly name: string;

    readonly environment: string;

    readonly deploymentPipeline: string;
  }
> = {
  "platform-governance":
    {
      id:
        "platform-governance",

      name:
        "Platform Governance Runtime",

      environment:
        "staging",

      deploymentPipeline:
        "governance-runtime-release.yaml"
    },

  "security-orchestration":
    {
      id:
        "security-orchestration",

      name:
        "Security Orchestration Pipeline",

      environment:
        "production",

      deploymentPipeline:
        "security-compliance-release.yaml"
    },

  "multi-agent-runtime":
    {
      id:
        "multi-agent-runtime",

      name:
        "Multi-Agent Runtime Executor",

      environment:
        "development",

      deploymentPipeline:
        "multi-agent-runtime-deploy.yaml"
    }
};

const DEPLOYMENT_STAGES = [
  {
    id:
      "validation",

    title:
      "Governance Validation",

    status:
      "COMPLETED",

    owner:
      "Reviewer Agent",

    description:
      "ExecutionPolicyEngine validation, audit evidence synchronization, compliance verification, and release governance approval.",

    duration:
      "3m 42s"
  },

  {
    id:
      "build",

    title:
      "Deterministic Build Runtime",

    status:
      "COMPLETED",

    owner:
      "Engineer Agent",

    description:
      "Type-safe build orchestration, artifact generation, observability instrumentation, and immutable deployment packaging.",

    duration:
      "8m 11s"
  },

  {
    id:
      "security",

    title:
      "Security & Compliance Scan",

    status:
      "RUNNING",

    owner:
      "Security Agent",

    description:
      "Dependency provenance validation, static analysis, compliance enforcement, and rollback-safe release verification.",

    duration:
      "5m 26s"
  },

  {
    id:
      "infrastructure",

    title:
      "Infrastructure Provisioning",

    status:
      "QUEUED",

    owner:
      "DevOps Agent",

    description:
      "Runtime orchestration provisioning, deployment topology synchronization, infrastructure governance, and telemetry registration.",

    duration:
      "--"
  },

  {
    id:
      "release",

    title:
      "Release Promotion",

    status:
      "WAITING",

    owner:
      "Reviewer Agent",

    description:
      "Production-safe rollout approval, rollback checkpoint preservation, and deterministic release activation.",

    duration:
      "--"
  }
];

const ENVIRONMENTS = [
  {
    name:
      "Development",

    state:
      "ACTIVE",

    deployments:
      "18",

    region:
      "ap-south-1"
  },

  {
    name:
      "Staging",

    state:
      "READY",

    deployments:
      "12",

    region:
      "eu-central-1"
  },

  {
    name:
      "Production",

    state:
      "PROTECTED",

    deployments:
      "32",

    region:
      "us-east-1"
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
    case "ACTIVE":
    case "READY":
    case "PROTECTED":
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

export default async function ProjectDeployPage({
  params
}: ProjectDeployPageProperties):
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
                Deployment Runtime Active
              </Badge>

              <Badge variant="outline">
                Rollback Safe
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
                Deployment orchestration workspace
              </h1>

              <p
                className={cn(
                  "mt-4 text-sm leading-9 text-muted-foreground sm:text-base"
                )}
              >
                Coordinate deterministic release
                orchestration, rollback-safe deployment
                workflows, governance approvals,
                infrastructure provisioning, observability
                synchronization, security validation, and
                enterprise-safe operational rollout for{" "}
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
                  "Environment",

                value:
                  project.environment.toUpperCase(),

                icon:
                  Globe
              },

              {
                label:
                  "Pipeline",

                value:
                  "LIVE",

                icon:
                  Workflow
              },

              {
                label:
                  "Deployments",

                value:
                  "62",

                icon:
                  Rocket
              },

              {
                label:
                  "Rollback Points",

                value:
                  "24",

                icon:
                  GitBranch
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
                  Release Pipeline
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
                  Sequential deployment orchestration
                </h2>

                <p
                  className={cn(
                    "mt-2 max-w-4xl text-sm leading-8 text-muted-foreground"
                  )}
                >
                  Enterprise-safe deployment runtime
                  integrating governance checkpoints,
                  rollback-safe infrastructure
                  orchestration, observability
                  synchronization, compliance validation,
                  and deterministic operational rollout.
                </p>
              </div>
            </div>

            <Link
              href={`/projects/${project.id}/audit`}
            >
              <Button
                rightIcon={
                  <ArrowRight className="h-4 w-4" />
                }
              >
                Audit Timeline
              </Button>
            </Link>
          </div>

          <div
            className={cn(
              "relative mt-10 space-y-8 before:absolute before:left-[35px] before:top-0 before:h-full before:w-px before:bg-border"
            )}
          >
            {DEPLOYMENT_STAGES.map(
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
                            <ShieldCheck
                              className={cn(
                                "h-4 w-4 text-primary"
                              )}
                            />

                            <span
                              className={cn(
                                "text-xs font-semibold text-primary"
                              )}
                            >
                              Rollback Safe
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
                <Cloud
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
                  Runtime Environments
                </div>

                <h2
                  className={cn(
                    "mt-1 text-2xl font-black tracking-tight"
                  )}
                >
                  Deployment topology
                </h2>
              </div>
            </div>

            <div
              className={cn(
                "mt-8 space-y-5"
              )}
            >
              {ENVIRONMENTS.map(
                (
                  environment
                ) => {
                  return (
                    <div
                      key={
                        environment.name
                      }
                      className={cn(
                        "rounded-2xl border border-border bg-background/50 p-5"
                      )}
                    >
                      <div
                        className={cn(
                          "flex flex-col gap-5"
                        )}
                      >
                        <div
                          className={cn(
                            "flex items-center justify-between gap-4"
                          )}
                        >
                          <div>
                            <div
                              className={cn(
                                "text-xl font-black tracking-tight"
                              )}
                            >
                              {
                                environment.name
                              }
                            </div>

                            <div
                              className={cn(
                                "mt-2 text-sm text-muted-foreground"
                              )}
                            >
                              {
                                environment.region
                              }
                            </div>
                          </div>

                          <Badge
                            variant={getStatusVariant(
                              environment.state
                            )}
                          >
                            {
                              environment.state
                            }
                          </Badge>
                        </div>

                        <div
                          className={cn(
                            "grid grid-cols-2 gap-4"
                          )}
                        >
                          <div
                            className={cn(
                              "rounded-2xl border border-border bg-card/50 px-4 py-4"
                            )}
                          >
                            <div
                              className={cn(
                                "text-[10px] font-semibold uppercase tracking-[0.2em] text-muted-foreground"
                              )}
                            >
                              Deployments
                            </div>

                            <div
                              className={cn(
                                "mt-3 text-2xl font-black tracking-tight"
                              )}
                            >
                              {
                                environment.deployments
                              }
                            </div>
                          </div>

                          <div
                            className={cn(
                              "rounded-2xl border border-border bg-card/50 px-4 py-4"
                            )}
                          >
                            <div
                              className={cn(
                                "text-[10px] font-semibold uppercase tracking-[0.2em] text-muted-foreground"
                              )}
                            >
                              Runtime
                            </div>

                            <div
                              className={cn(
                                "mt-3 text-lg font-black tracking-tight"
                              )}
                            >
                              Stable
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
                  Deployment activity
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
                    "Security Agent synchronized compliance scan telemetry",

                  timestamp:
                    "2 minutes ago"
                },

                {
                  title:
                    "Rollback checkpoint preserved before infrastructure mutation",

                  timestamp:
                    "6 minutes ago"
                },

                {
                  title:
                    "Deployment runtime provisioning queued for staging cluster",

                  timestamp:
                    "11 minutes ago"
                },

                {
                  title:
                    "Reviewer Agent awaiting operational rollout approval",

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
                <Terminal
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
                  Deployment Controls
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
                Resume Deployment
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
                  <Server className="h-5 w-5" />
                }
              >
                Synchronize Infrastructure
              </Button>

              <Button
                variant="outline"
                leftIcon={
                  <AlertTriangle className="h-5 w-5" />
                }
              >
                Escalate Deployment Issue
              </Button>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}