"use client";

import * as React from "react";

import {
  ArrowDown,
  ShieldCheck,
  Workflow
} from "lucide-react";

import { cn } from "@/lib/utils";

import {
  AgentStatusBadge,
  type AgentExecutionStatus
} from "@/components/agents/AgentStatusBadge";

import { Badge } from "@/components/common/Badge";

export interface OrganizationAgentNode {
  readonly id: string;

  readonly name: string;

  readonly role: string;

  readonly description: string;

  readonly status: AgentExecutionStatus;

  readonly parentId?: string;

  readonly responsibilities?: string[];

  readonly escalationTarget?: string;
}

export interface AgentOrganizationChartProperties {
  readonly agents: OrganizationAgentNode[];

  readonly className?: string;
}

function buildHierarchy(
  agents: OrganizationAgentNode[]
): Map<
  string | undefined,
  OrganizationAgentNode[]
> {
  const hierarchy = new Map<
    string | undefined,
    OrganizationAgentNode[]
  >();

  for (const agent of agents) {
    const key = agent.parentId;

    const existing =
      hierarchy.get(key) ?? [];

    existing.push(agent);

    hierarchy.set(key, existing);
  }

  return hierarchy;
}

function AgentNode({
  agent
}: {
  readonly agent: OrganizationAgentNode;
}): React.ReactElement {
  return (
    <div
      className={cn(
        "relative overflow-hidden rounded-2xl border border-border",
        "bg-card/80 p-5 backdrop-blur-sm",
        "transition-all duration-300",
        "hover:border-primary/40",
        "hover:shadow-workflow"
      )}
    >
      <div
        className={cn(
          "absolute inset-x-0 top-0 h-[2px]",
          "bg-gradient-to-r from-primary/0 via-primary to-cyan-400/0",
          "opacity-60"
        )}
      />

      <div className="space-y-4">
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
                "flex flex-wrap items-center gap-2"
              )}
            >
              <h3
                className={cn(
                  "text-base font-semibold tracking-tight"
                )}
              >
                {agent.name}
              </h3>

              <AgentStatusBadge
                status={agent.status}
                pulse
              />
            </div>

            <div
              className={cn(
                "flex flex-wrap items-center gap-2"
              )}
            >
              <Badge variant="outline">
                {agent.role}
              </Badge>

              <Badge variant="terminal">
                Autonomous Agent
              </Badge>
            </div>
          </div>

          <div
            className={cn(
              "flex h-11 w-11 shrink-0 items-center justify-center",
              "rounded-xl border border-primary/20",
              "bg-primary/10"
            )}
          >
            <Workflow
              className={cn(
                "h-5 w-5 text-primary"
              )}
            />
          </div>
        </div>

        <p
          className={cn(
            "text-sm leading-7 text-muted-foreground"
          )}
        >
          {agent.description}
        </p>

        {agent.responsibilities &&
        agent.responsibilities.length >
          0 ? (
          <div
            className={cn(
              "space-y-2"
            )}
          >
            <div
              className={cn(
                "text-xs font-medium uppercase tracking-wide text-muted-foreground"
              )}
            >
              Responsibilities
            </div>

            <div
              className={cn(
                "flex flex-wrap gap-2"
              )}
            >
              {agent.responsibilities.map(
                (
                  responsibility
                ) => {
                  return (
                    <Badge
                      key={`${agent.id}-${responsibility}`}
                      variant="secondary"
                    >
                      {
                        responsibility
                      }
                    </Badge>
                  );
                }
              )}
            </div>
          </div>
        ) : null}

        {agent.escalationTarget ? (
          <div
            className={cn(
              "flex items-center gap-2 rounded-lg",
              "border border-border bg-background/40 px-3 py-2"
            )}
          >
            <ShieldCheck
              className={cn(
                "h-4 w-4 text-primary"
              )}
            />

            <span
              className={cn(
                "text-sm text-muted-foreground"
              )}
            >
              Escalates to{" "}
              <span className="font-medium text-foreground">
                {
                  agent.escalationTarget
                }
              </span>
            </span>
          </div>
        ) : null}
      </div>
    </div>
  );
}

function HierarchyLevel({
  agents,
  hierarchy,
  level = 0
}: {
  readonly agents: OrganizationAgentNode[];

  readonly hierarchy: Map<
    string | undefined,
    OrganizationAgentNode[]
  >;

  readonly level?: number;
}): React.ReactElement {
  return (
    <div
      className={cn(
        "flex flex-col items-center gap-8"
      )}
    >
      <div
        className={cn(
          "grid w-full gap-6",
          agents.length === 1
            ? "grid-cols-1"
            : agents.length === 2
              ? "grid-cols-1 lg:grid-cols-2"
              : "grid-cols-1 lg:grid-cols-2 xl:grid-cols-3"
        )}
      >
        {agents.map((agent) => {
          return (
            <div
              key={agent.id}
              className={cn(
                "flex flex-col items-center gap-6"
              )}
            >
              <AgentNode agent={agent} />

              {hierarchy.get(agent.id)
                ?.length ? (
                <>
                  <div
                    className={cn(
                      "flex flex-col items-center"
                    )}
                  >
                    <div
                      className={cn(
                        "h-10 w-px bg-border"
                      )}
                    />

                    <div
                      className={cn(
                        "flex h-10 w-10 items-center justify-center",
                        "rounded-full border border-border",
                        "bg-background"
                      )}
                    >
                      <ArrowDown
                        className={cn(
                          "h-4 w-4 text-muted-foreground"
                        )}
                      />
                    </div>
                  </div>

                  <HierarchyLevel
                    agents={
                      hierarchy.get(
                        agent.id
                      ) ?? []
                    }
                    hierarchy={
                      hierarchy
                    }
                    level={level + 1}
                  />
                </>
              ) : null}
            </div>
          );
        })}
      </div>
    </div>
  );
}

export function AgentOrganizationChart({
  agents,
  className
}: AgentOrganizationChartProperties): React.ReactElement {
  const hierarchy = React.useMemo(() => {
    return buildHierarchy(agents);
  }, [agents]);

  const rootAgents =
    hierarchy.get(undefined) ?? [];

  return (
    <div
      className={cn(
        "rounded-2xl border border-border",
        "bg-card/80 p-6 backdrop-blur-sm",
        className
      )}
    >
      <div
        className={cn(
          "mb-8 flex flex-col gap-4",
          "lg:flex-row lg:items-center lg:justify-between"
        )}
      >
        <div>
          <h2
            className={cn(
              "text-2xl font-semibold tracking-tight"
            )}
          >
            Autonomous Agent Organization
          </h2>

          <p
            className={cn(
              "mt-2 text-sm text-muted-foreground"
            )}
          >
            Deterministic governance-driven
            multi-agent orchestration hierarchy
          </p>
        </div>

        <div
          className={cn(
            "flex flex-wrap items-center gap-2"
          )}
        >
          <Badge variant="terminal">
            {agents.length} Agents
          </Badge>

          <Badge variant="outline">
            Deterministic Execution
          </Badge>

          <Badge variant="success">
            Governance Enabled
          </Badge>
        </div>
      </div>

      {rootAgents.length === 0 ? (
        <div
          className={cn(
            "flex flex-col items-center justify-center gap-4",
            "rounded-2xl border border-dashed border-border",
            "px-6 py-20 text-center"
          )}
        >
          <Workflow
            className={cn(
              "h-10 w-10 text-muted-foreground"
            )}
          />

          <div className="space-y-2">
            <h3
              className={cn(
                "text-lg font-medium"
              )}
            >
              No organization hierarchy defined
            </h3>

            <p
              className={cn(
                "max-w-lg text-sm text-muted-foreground"
              )}
            >
              Agent hierarchy visualization
              requires governance-linked
              orchestration relationships.
            </p>
          </div>
        </div>
      ) : (
        <HierarchyLevel
          agents={rootAgents}
          hierarchy={hierarchy}
        />
      )}
    </div>
  );
}

export default AgentOrganizationChart;