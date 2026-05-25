import Link from "next/link";

import {
  ArrowRight,
  Bot,
  CheckCircle2,
  GitBranch,
  Layers3,
  ShieldAlert,
  Sparkles,
  Workflow
} from "lucide-react";

import { cn } from "@/lib/utils";

import { Badge } from "@/components/common/Badge";

import { Button } from "@/components/common/Button";

const PLATFORM_CAPABILITIES = [
  {
    title:
      "Deterministic Orchestration",

    description:
      "Sequential execution pipelines with reproducible workflows, execution traceability, rollback safety, and structured governance enforcement.",

    icon: Workflow
  },

  {
    title:
      "Multi-Agent Coordination",

    description:
      "CEO, CTO, Engineer, Security, DevOps, and Reviewer agents operating through policy-aware orchestration layers.",

    icon: Bot
  },

  {
    title:
      "Enterprise Governance",

    description:
      "Audit-first execution with escalation workflows, compliance validation, operational approvals, and immutable evidence preservation.",

    icon: ShieldAlert
  },

  {
    title:
      "Operational Resilience",

    description:
      "Failure-safe execution patterns, rollback readiness, deployment traceability, and observability-first runtime management.",

    icon: Layers3
  }
];

const AGENTS = [
  {
    name: "CEO Agent",

    responsibilities:
      "Roadmap generation, milestone decomposition, stakeholder alignment, governance planning."
  },

  {
    name: "CTO Agent",

    responsibilities:
      "Architecture design, infrastructure planning, API governance, scalability validation."
  },

  {
    name: "Engineer Agent",

    responsibilities:
      "Deterministic implementation generation, testing, instrumentation, repository orchestration."
  },

  {
    name: "Security Agent",

    responsibilities:
      "Threat modeling, static analysis, dependency auditing, compliance enforcement."
  },

  {
    name: "DevOps Agent",

    responsibilities:
      "Infrastructure orchestration, deployment automation, rollback validation, disaster recovery."
  },

  {
    name: "Reviewer Agent",

    responsibilities:
      "Release governance, audit evidence generation, approval workflows, operational reporting."
  }
];

const GOVERNANCE_PRINCIPLES = [
  "Deterministic execution only",

  "Security-first orchestration",

  "Explicit escalation handling",

  "Audit evidence preservation",

  "Rollback compatibility mandatory",

  "Policy validation before execution",

  "Operational resilience prioritized",

  "No speculative guarantees"
];

export default function HomePage():
  React.ReactElement {
  return (
    <div
      className={cn(
        "relative overflow-hidden"
      )}
    >
      <section
        className={cn(
          "relative border-b border-border/60"
        )}
      >
        <div
          className={cn(
            "mx-auto flex w-full max-w-[1600px] flex-col gap-20 px-6 py-24"
          )}
        >
          <div
            className={cn(
              "grid grid-cols-1 gap-16 xl:grid-cols-[1.2fr_0.8fr]"
            )}
          >
            <div
              className={cn(
                "space-y-10"
              )}
            >
              <div
                className={cn(
                  "flex flex-wrap items-center gap-3"
                )}
              >
                <Badge variant="terminal">
                  Enterprise Autonomous SDLC
                </Badge>

                <Badge variant="success">
                  Governance Active
                </Badge>

                <Badge variant="outline">
                  Deterministic Runtime
                </Badge>
              </div>

              <div
                className={cn(
                  "space-y-8"
                )}
              >
                <h1
                  className={cn(
                    "max-w-5xl text-5xl font-black tracking-tight",
                    "sm:text-6xl xl:text-7xl"
                  )}
                >
                  Deterministic
                  multi-agent AI
                  orchestration
                  for enterprise
                  software delivery.
                </h1>

                <p
                  className={cn(
                    "max-w-3xl text-lg leading-9 text-muted-foreground"
                  )}
                >
                  AutoCTO is a
                  governance-first
                  autonomous SDLC
                  orchestration platform
                  focused on secure
                  execution,
                  reproducibility,
                  auditability,
                  operational safety,
                  escalation handling,
                  and resilient
                  infrastructure
                  delivery.
                </p>
              </div>

              <div
                className={cn(
                  "flex flex-wrap items-center gap-4"
                )}
              >
                <Link
                  href="/projects"
                >
                  <Button
                    size="lg"
                    rightIcon={
                      <ArrowRight className="h-5 w-5" />
                    }
                  >
                    Open Projects
                  </Button>
                </Link>

                <Link
                  href="/projects/demo/workflow"
                >
                  <Button
                    size="lg"
                    variant="outline"
                    leftIcon={
                      <Workflow className="h-5 w-5" />
                    }
                  >
                    Explore Workflow
                  </Button>
                </Link>
              </div>

              <div
                className={cn(
                  "grid grid-cols-1 gap-4 pt-4 sm:grid-cols-3"
                )}
              >
                <div
                  className={cn(
                    "rounded-2xl border border-border bg-card/50 p-5 backdrop-blur-sm"
                  )}
                >
                  <div
                    className={cn(
                      "text-3xl font-bold"
                    )}
                  >
                    24
                  </div>

                  <div
                    className={cn(
                      "mt-2 text-sm text-muted-foreground"
                    )}
                  >
                    Structured build
                    phases
                  </div>
                </div>

                <div
                  className={cn(
                    "rounded-2xl border border-border bg-card/50 p-5 backdrop-blur-sm"
                  )}
                >
                  <div
                    className={cn(
                      "text-3xl font-bold"
                    )}
                  >
                    504+
                  </div>

                  <div
                    className={cn(
                      "mt-2 text-sm text-muted-foreground"
                    )}
                  >
                    Enterprise-grade
                    implementation
                    files
                  </div>
                </div>

                <div
                  className={cn(
                    "rounded-2xl border border-border bg-card/50 p-5 backdrop-blur-sm"
                  )}
                >
                  <div
                    className={cn(
                      "text-3xl font-bold"
                    )}
                  >
                    6
                  </div>

                  <div
                    className={cn(
                      "mt-2 text-sm text-muted-foreground"
                    )}
                  >
                    Coordinated
                    governance-aware
                    agents
                  </div>
                </div>
              </div>
            </div>

            <div
              className={cn(
                "relative"
              )}
            >
              <div
                className={cn(
                  "absolute inset-0 rounded-[32px] bg-primary/10 blur-3xl"
                )}
              />

              <div
                className={cn(
                  "relative overflow-hidden rounded-[32px] border border-border bg-card/80 p-8 backdrop-blur-xl"
                )}
              >
                <div
                  className={cn(
                    "flex items-center justify-between border-b border-border pb-6"
                  )}
                >
                  <div
                    className={cn(
                      "space-y-1"
                    )}
                  >
                    <div
                      className={cn(
                        "text-lg font-semibold"
                      )}
                    >
                      AutoCTO Runtime
                    </div>

                    <div
                      className={cn(
                        "text-sm text-muted-foreground"
                      )}
                    >
                      Governance-aware
                      orchestration
                    </div>
                  </div>

                  <Badge variant="running">
                    Active
                  </Badge>
                </div>

                <div
                  className={cn(
                    "space-y-5 py-8"
                  )}
                >
                  {[
                    "ExecutionPolicyEngine initialized",
                    "Guardrail validation completed",
                    "Reviewer Agent awaiting approval",
                    "Deployment rollback checkpoint created",
                    "Security Agent compliance scan completed"
                  ].map(
                    (
                      event
                    ) => {
                      return (
                        <div
                          key={
                            event
                          }
                          className={cn(
                            "flex items-start gap-4 rounded-2xl border border-border bg-background/40 p-4"
                          )}
                        >
                          <div
                            className={cn(
                              "mt-1 flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-emerald-500/10"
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
                              "space-y-1"
                            )}
                          >
                            <div
                              className={cn(
                                "text-sm font-medium"
                              )}
                            >
                              {
                                event
                              }
                            </div>

                            <div
                              className={cn(
                                "text-xs text-muted-foreground"
                              )}
                            >
                              Deterministic
                              execution
                              trace
                              preserved
                            </div>
                          </div>
                        </div>
                      );
                    }
                  )}
                </div>

                <div
                  className={cn(
                    "rounded-2xl border border-primary/20 bg-primary/5 p-5"
                  )}
                >
                  <div
                    className={cn(
                      "flex items-start gap-4"
                    )}
                  >
                    <div
                      className={cn(
                        "flex h-10 w-10 items-center justify-center rounded-xl bg-primary/10"
                      )}
                    >
                      <Sparkles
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
                        Deterministic
                        orchestration
                        enabled
                      </div>

                      <p
                        className={cn(
                          "text-sm leading-7 text-muted-foreground"
                        )}
                      >
                        All workflows
                        operate under
                        governance
                        validation,
                        audit evidence
                        preservation,
                        rollback-safe
                        deployment
                        orchestration,
                        and escalation
                        enforcement.
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div
            className={cn(
              "grid grid-cols-1 gap-6 xl:grid-cols-4"
            )}
          >
            {PLATFORM_CAPABILITIES.map(
              (
                capability
              ) => {
                const Icon =
                  capability.icon;

                return (
                  <div
                    key={
                      capability.title
                    }
                    className={cn(
                      "rounded-3xl border border-border bg-card/50 p-6 backdrop-blur-sm",
                      "transition-all duration-300 hover:-translate-y-1 hover:border-primary/30"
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

                    <div
                      className={cn(
                        "mt-6 space-y-3"
                      )}
                    >
                      <h3
                        className={cn(
                          "text-xl font-semibold tracking-tight"
                        )}
                      >
                        {
                          capability.title
                        }
                      </h3>

                      <p
                        className={cn(
                          "text-sm leading-7 text-muted-foreground"
                        )}
                      >
                        {
                          capability.description
                        }
                      </p>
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
          "border-b border-border/60"
        )}
      >
        <div
          className={cn(
            "mx-auto flex w-full max-w-[1600px] flex-col gap-14 px-6 py-24"
          )}
        >
          <div
            className={cn(
              "max-w-4xl space-y-5"
            )}
          >
            <Badge variant="outline">
              Coordinated Agent Architecture
            </Badge>

            <h2
              className={cn(
                "text-4xl font-black tracking-tight"
              )}
            >
              Governance-aware
              autonomous SDLC
              coordination.
            </h2>

            <p
              className={cn(
                "text-lg leading-9 text-muted-foreground"
              )}
            >
              Specialized agents
              operate through
              deterministic
              orchestration and
              shared governance
              systems to ensure
              operational safety,
              auditability,
              compliance
              validation, and
              resilient execution.
            </p>
          </div>

          <div
            className={cn(
              "grid grid-cols-1 gap-6 xl:grid-cols-2"
            )}
          >
            {AGENTS.map(
              (
                agent
              ) => {
                return (
                  <div
                    key={
                      agent.name
                    }
                    className={cn(
                      "rounded-3xl border border-border bg-card/60 p-7 backdrop-blur-sm"
                    )}
                  >
                    <div
                      className={cn(
                        "flex items-center gap-3"
                      )}
                    >
                      <div
                        className={cn(
                          "flex h-12 w-12 items-center justify-center rounded-2xl border border-primary/20 bg-primary/10"
                        )}
                      >
                        <Bot
                          className={cn(
                            "h-6 w-6 text-primary"
                          )}
                        />
                      </div>

                      <div>
                        <h3
                          className={cn(
                            "text-xl font-semibold tracking-tight"
                          )}
                        >
                          {
                            agent.name
                          }
                        </h3>

                        <div
                          className={cn(
                            "mt-1 text-sm text-muted-foreground"
                          )}
                        >
                          Deterministic
                          execution
                          participant
                        </div>
                      </div>
                    </div>

                    <p
                      className={cn(
                        "mt-6 text-sm leading-8 text-muted-foreground"
                      )}
                    >
                      {
                        agent.responsibilities
                      }
                    </p>
                  </div>
                );
              }
            )}
          </div>
        </div>
      </section>

      <section>
        <div
          className={cn(
            "mx-auto flex w-full max-w-[1600px] flex-col gap-16 px-6 py-24"
          )}
        >
          <div
            className={cn(
              "grid grid-cols-1 gap-16 xl:grid-cols-[0.9fr_1.1fr]"
            )}
          >
            <div
              className={cn(
                "space-y-6"
              )}
            >
              <Badge variant="warning">
                Governance Principles
              </Badge>

              <h2
                className={cn(
                  "text-4xl font-black tracking-tight"
                )}
              >
                Audit-first
                operational
                execution.
              </h2>

              <p
                className={cn(
                  "text-lg leading-9 text-muted-foreground"
                )}
              >
                AutoCTO enforces
                structured
                governance rules
                across orchestration,
                deployment,
                security,
                architecture
                generation, and
                release management.
              </p>

              <div
                className={cn(
                  "flex flex-wrap items-center gap-4 pt-2"
                )}
              >
                <Link
                  href="/projects"
                >
                  <Button
                    rightIcon={
                      <GitBranch className="h-5 w-5" />
                    }
                  >
                    View Active Projects
                  </Button>
                </Link>
              </div>
            </div>

            <div
              className={cn(
                "grid grid-cols-1 gap-4 sm:grid-cols-2"
              )}
            >
              {GOVERNANCE_PRINCIPLES.map(
                (
                  principle
                ) => {
                  return (
                    <div
                      key={
                        principle
                      }
                      className={cn(
                        "flex items-start gap-4 rounded-2xl border border-border bg-card/60 p-5 backdrop-blur-sm"
                      )}
                    >
                      <div
                        className={cn(
                          "mt-1 flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-primary/10"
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
                          "text-sm font-medium leading-7"
                        )}
                      >
                        {
                          principle
                        }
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