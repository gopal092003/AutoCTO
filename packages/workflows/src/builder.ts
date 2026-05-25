/* =========================================================
 * AutoCTO Workflow Builder
 * ========================================================= */

import {
  nanoid,
} from "nanoid";

import {
  logger,
} from "@autocto/logger";

import {
  createWorkflow,
  type WorkflowBuilder,
} from "./dsl";

import type {
  WorkflowDefinition,
  WorkflowStep,
} from "@autocto/schemas/src/workflow";

/* =========================================================
 * Types
 * ========================================================= */

export interface BuilderTemplate {
  id: string;

  name: string;

  description?: string;

  category?: string;

  workflow: WorkflowDefinition;
}

export interface BuilderExportResult {
  id: string;

  name: string;

  json: string;

  workflow: WorkflowDefinition;

  exportedAt: Date;
}

/* =========================================================
 * Template Registry
 * ========================================================= */

const templateRegistry =
  new Map<
    string,
    BuilderTemplate
  >();

/* =========================================================
 * Builder Factory
 * ========================================================= */

export const workflowBuilder =
  (
    name: string,
    options?: {
      version?: string;

      description?: string;
    }
  ): WorkflowBuilder => {
    return createWorkflow(
      {
        name,

        version:
          options?.version,

        description:
          options?.description,
      }
    );
  };

/* =========================================================
 * Workflow Presets
 * ========================================================= */

export const createDeploymentWorkflow =
  (
    projectId: string
  ): WorkflowBuilder => {
    const builder =
      workflowBuilder(
        "deployment-workflow",
        {
          description:
            "Production deployment workflow",
        }
      );

    builder
      .addStep({
        id: "validate",

        name:
          "Validate Build",

        type:
          "SCRIPT",

        configuration:
          {
            script:
              "npm run validate",
          },
      })

      .addStep({
        id: "test",

        name:
          "Run Tests",

        type:
          "SCRIPT",

        dependsOn: [
          "validate",
        ],

        configuration:
          {
            script:
              "npm test",
          },
      })

      .addStep({
        id: "build",

        name:
          "Build Application",

        type:
          "SCRIPT",

        dependsOn: [
          "test",
        ],

        configuration:
          {
            script:
              "npm run build",
          },
      })

      .addStep({
        id: "deploy",

        name:
          "Deploy",

        type:
          "HTTP",

        dependsOn: [
          "build",
        ],

        configuration:
          {
            method:
              "POST",

            url: `/api/projects/${projectId}/deploy`,
          },
      });

    return builder;
  };

export const createAiReviewWorkflow =
  (): WorkflowBuilder => {
    const builder =
      workflowBuilder(
        "ai-review-workflow",
        {
          description:
            "AI powered code review pipeline",
        }
      );

    builder
      .addAgentStep(
        "Code Analysis",
        "agent-code-analyzer",
        {
          id:
            "analysis",
        }
      )

      .addAgentStep(
        "Security Scan",
        "agent-security",
        {
          id:
            "security",

          dependsOn: [
            "analysis",
          ],
        }
      )

      .addAgentStep(
        "Optimization Suggestions",
        "agent-optimizer",
        {
          id:
            "optimization",

          dependsOn: [
            "security",
          ],
        }
      );

    return builder;
  };

export const createIncidentWorkflow =
  (): WorkflowBuilder => {
    const builder =
      workflowBuilder(
        "incident-response",
        {
          description:
            "Incident response automation workflow",
        }
      );

    builder
      .addStep({
        id:
          "detect",

        name:
          "Detect Incident",

        type:
          "CONDITION",

        configuration:
          {
            expression:
              "severity >= HIGH",
          },
      })

      .addStep({
        id:
          "notify",

        name:
          "Notify Team",

        type:
          "NOTIFICATION",

        dependsOn: [
          "detect",
        ],

        configuration:
          {
            channels: [
              "slack",
              "email",
            ],
          },
      })

      .addStep({
        id:
          "rollback",

        name:
          "Rollback Deployment",

        type:
          "SCRIPT",

        dependsOn: [
          "notify",
        ],

        configuration:
          {
            script:
              "rollback.sh",
          },
      });

    return builder;
  };

/* =========================================================
 * Template Management
 * ========================================================= */

export const registerTemplate =
  (
    input: Omit<
      BuilderTemplate,
      "id"
    > & {
      id?: string;
    }
  ): BuilderTemplate => {
    const template: BuilderTemplate =
      {
        id:
          input.id ??
          nanoid(),

        name:
          input.name,

        description:
          input.description,

        category:
          input.category,

        workflow:
          input.workflow,
      };

    templateRegistry.set(
      template.id,
      template
    );

    logger.info({
      message:
        "Workflow template registered",

      templateId:
        template.id,

      name:
        template.name,
    });

    return template;
  };

export const getTemplate =
  (
    id: string
  ): BuilderTemplate | null => {
    return (
      templateRegistry.get(
        id
      ) ?? null
    );
  };

export const listTemplates =
  (): BuilderTemplate[] => {
    return Array.from(
      templateRegistry.values()
    );
  };

export const removeTemplate =
  (
    id: string
  ): boolean => {
    return templateRegistry.delete(
      id
    );
  };

/* =========================================================
 * Workflow Cloning
 * ========================================================= */

export const cloneWorkflow =
  (
    workflow: WorkflowDefinition,
    overrides?: {
      version?: string;
    }
  ): WorkflowDefinition => {
    return {
      ...workflow,

      version:
        overrides?.version ??
        workflow.version,

      steps:
        workflow.steps.map(
          (
            step
          ) => ({
            ...step,

            id:
              nanoid(),
          })
        ),
    };
  };

/* =========================================================
 * Workflow Merging
 * ========================================================= */

export const mergeWorkflows =
  (
    workflows: WorkflowDefinition[]
  ): WorkflowDefinition => {
    const mergedSteps: WorkflowStep[] =
      [];

    const mergedVariables: WorkflowDefinition["variables"] =
      [];

    for (const workflow of workflows) {
      mergedSteps.push(
        ...workflow.steps
      );

      mergedVariables.push(
        ...workflow.variables
      );
    }

    return {
      version:
        "1.0.0",

      trigger: {
        type:
          "MANUAL",

        enabled: true,

        timezone:
          "UTC",
      },

      variables:
        mergedVariables,

      steps:
        mergedSteps,

      parallel: false,

      timeoutMs:
        Math.max(
          ...workflows.map(
            (
              workflow
            ) =>
              workflow.timeoutMs
          )
        ),

      metadata: {
        merged: true,

        workflows:
          workflows.length,
      },
    };
  };

/* =========================================================
 * Workflow Export
 * ========================================================= */

export const exportWorkflow =
  (
    name: string,
    workflow: WorkflowDefinition
  ): BuilderExportResult => {
    const json =
      JSON.stringify(
        workflow,
        null,
        2
      );

    return {
      id:
        nanoid(),

      name,

      json,

      workflow,

      exportedAt:
        new Date(),
    };
  };

/* =========================================================
 * Workflow Import
 * ========================================================= */

export const importWorkflow =
  (
    value: string
  ): WorkflowDefinition => {
    return JSON.parse(
      value
    ) as WorkflowDefinition;
  };

/* =========================================================
 * Workflow Statistics
 * ========================================================= */

export const getWorkflowStats =
  (
    workflow: WorkflowDefinition
  ) => {
    const stepTypes =
      workflow.steps.reduce<
        Record<
          string,
          number
        >
      >(
        (
          accumulator,
          step
        ) => {
          accumulator[
            step.type
          ] =
            (
              accumulator[
                step.type
              ] ?? 0
            ) + 1;

          return accumulator;
        },
        {}
      );

    return {
      totalSteps:
        workflow.steps.length,

      parallel:
        workflow.parallel,

      timeoutMs:
        workflow.timeoutMs,

      variables:
        workflow.variables
          .length,

      stepTypes,
    };
  };

/* =========================================================
 * Default Templates
 * ========================================================= */

registerTemplate({
  name:
    "basic-deployment",

  category:
    "deployment",

  description:
    "Basic CI/CD deployment workflow",

  workflow:
    createDeploymentWorkflow(
      "project-demo"
    ).build()
      .definition,
});

registerTemplate({
  name:
    "ai-code-review",

  category:
    "ai",

  description:
    "AI-powered review workflow",

  workflow:
    createAiReviewWorkflow()
      .build()
      .definition,
});

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  workflowBuilder,

  createDeploymentWorkflow,

  createAiReviewWorkflow,

  createIncidentWorkflow,

  registerTemplate,

  getTemplate,

  listTemplates,

  removeTemplate,

  cloneWorkflow,

  mergeWorkflows,

  exportWorkflow,

  importWorkflow,

  getWorkflowStats,
};