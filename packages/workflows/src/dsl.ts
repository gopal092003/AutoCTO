/* =========================================================
 * AutoCTO Workflow DSL
 * ========================================================= */

import {
  Graph,
  alg,
} from "@dagrejs/graphlib";

import {
  nanoid,
} from "nanoid";

import {
  logger,
} from "@autocto/logger";

import {
  workflowDefinitionSchema,
  workflowStepSchema,
  type WorkflowDefinition,
  type WorkflowStep,
  type WorkflowStepType,
} from "@autocto/schemas/src/workflow";

/* =========================================================
 * Types
 * ========================================================= */

export interface WorkflowBuilderConfig {
  name: string;

  version?: string;

  description?: string;
}

export interface WorkflowDslResult {
  id: string;

  name: string;

  definition: WorkflowDefinition;

  valid: boolean;

  errors: string[];
}

export interface StepBuilderInput {
  id?: string;

  name: string;

  type: WorkflowStepType;

  description?: string;

  configuration?: Record<
    string,
    unknown
  >;

  dependsOn?: string[];

  conditions?: string[];

  enabled?: boolean;

  timeoutMs?: number;

  retryAttempts?: number;

  retryDelayMs?: number;

  metadata?: Record<
    string,
    unknown
  >;
}

/* =========================================================
 * Workflow Builder
 * ========================================================= */

export class WorkflowBuilder {
  private readonly id: string;

  private readonly name: string;

  private readonly version: string;

  private readonly description?: string;

  private readonly steps =
    new Map<
      string,
      WorkflowStep
    >();

  private trigger: WorkflowDefinition["trigger"] =
    {
      type:
        "MANUAL",

      enabled: true,

      timezone:
        "UTC",
    };

  private variables:
    WorkflowDefinition["variables"] =
    [];

  private metadata:
    WorkflowDefinition["metadata"] =
    {};

  private parallel =
    false;

  private timeoutMs =
    3600000;

  constructor(
    config: WorkflowBuilderConfig
  ) {
    this.id = nanoid();

    this.name =
      config.name;

    this.version =
      config.version ??
      "1.0.0";

    this.description =
      config.description;
  }

  /* ======================================================
   * Trigger
   * ====================================================== */

  setTrigger(
    trigger: WorkflowDefinition["trigger"]
  ): this {
    this.trigger =
      trigger;

    return this;
  }

  /* ======================================================
   * Variables
   * ====================================================== */

  addVariable(
    key: string,
    value: unknown,
    options?: {
      secret?: boolean;

      description?: string;
    }
  ): this {
    this.variables.push(
      {
        key,

        value,

        secret:
          options?.secret ??
          false,

        description:
          options?.description,
      }
    );

    return this;
  }

  /* ======================================================
   * Steps
   * ====================================================== */

  addStep(
    input: StepBuilderInput
  ): this {
    const step =
      workflowStepSchema.parse(
        {
          id:
            input.id ??
            nanoid(),

          name:
            input.name,

          type:
            input.type,

          description:
            input.description,

          configuration:
            input.configuration ??
            {},

          dependsOn:
            input.dependsOn ??
            [],

          conditions:
            input.conditions ??
            [],

          enabled:
            input.enabled ??
            true,

          timeoutMs:
            input.timeoutMs ??
            300000,

          retryAttempts:
            input.retryAttempts ??
            3,

          retryDelayMs:
            input.retryDelayMs ??
            1000,

          metadata:
            input.metadata,
        }
      );

    if (
      this.steps.has(
        step.id
      )
    ) {
      throw new Error(
        `Step already exists: ${step.id}`
      );
    }

    this.steps.set(
      step.id,
      step
    );

    return this;
  }

  /* ======================================================
   * Helper Methods
   * ====================================================== */

  addAgentStep(
    name: string,
    agentId: string,
    options?: Partial<StepBuilderInput>
  ): this {
    return this.addStep(
      {
        name,

        type:
          "AGENT",

        configuration:
          {
            agentId,
          },

        ...options,
      }
    );
  }

  addHttpStep(
    name: string,
    config: {
      method: string;

      url: string;

      headers?: Record<
        string,
        string
      >;

      body?: unknown;
    },
    options?: Partial<StepBuilderInput>
  ): this {
    return this.addStep(
      {
        name,

        type:
          "HTTP",

        configuration:
          config,

        ...options,
      }
    );
  }

  addDelayStep(
    name: string,
    delayMs: number,
    options?: Partial<StepBuilderInput>
  ): this {
    return this.addStep(
      {
        name,

        type:
          "DELAY",

        configuration:
          {
            delayMs,
          },

        ...options,
      }
    );
  }

  addConditionStep(
    name: string,
    expression: string,
    options?: Partial<StepBuilderInput>
  ): this {
    return this.addStep(
      {
        name,

        type:
          "CONDITION",

        configuration:
          {
            expression,
          },

        ...options,
      }
    );
  }

  /* ======================================================
   * Metadata
   * ====================================================== */

  setMetadata(
    metadata: Record<
      string,
      unknown
    >
  ): this {
    this.metadata =
      metadata;

    return this;
  }

  setParallel(
    enabled: boolean
  ): this {
    this.parallel =
      enabled;

    return this;
  }

  setTimeout(
    timeoutMs: number
  ): this {
    this.timeoutMs =
      timeoutMs;

    return this;
  }

  /* ======================================================
   * Validation
   * ====================================================== */

  validate(): {
    valid: boolean;

    errors: string[];
  } {
    const errors: string[] =
      [];

    /**
     * Step Existence
     */

    if (
      this.steps.size ===
      0
    ) {
      errors.push(
        "Workflow must contain at least one step"
      );
    }

    /**
     * Dependency Validation
     */

    for (const step of this.steps.values()) {
      for (const dependency of step.dependsOn) {
        if (
          !this.steps.has(
            dependency
          )
        ) {
          errors.push(
            `Step "${step.name}" depends on missing step "${dependency}"`
          );
        }
      }
    }

    /**
     * DAG Validation
     */

    try {
      const graph =
        this.buildGraph();

      if (
        !alg.isAcyclic(
          graph
        )
      ) {
        errors.push(
          "Workflow contains cyclic dependencies"
        );
      }
    } catch (error) {
      errors.push(
        error instanceof
          Error
          ? error.message
          : "Workflow graph validation failed"
      );
    }

    /**
     * Schema Validation
     */

    try {
      workflowDefinitionSchema.parse(
        this.buildDefinition()
      );
    } catch (error) {
      errors.push(
        error instanceof
          Error
          ? error.message
          : "Workflow schema validation failed"
      );
    }

    return {
      valid:
        errors.length ===
        0,

      errors,
    };
  }

  /* ======================================================
   * Graph Builder
   * ====================================================== */

  private buildGraph(): Graph {
    const graph =
      new Graph({
        directed: true,
      });

    for (const step of this.steps.values()) {
      graph.setNode(
        step.id
      );

      for (const dependency of step.dependsOn) {
        graph.setEdge(
          dependency,
          step.id
        );
      }
    }

    return graph;
  }

  /* ======================================================
   * Build Definition
   * ====================================================== */

  buildDefinition(): WorkflowDefinition {
    return workflowDefinitionSchema.parse(
      {
        version:
          this.version,

        trigger:
          this.trigger,

        variables:
          this.variables,

        steps: Array.from(
          this.steps.values()
        ),

        parallel:
          this.parallel,

        timeoutMs:
          this.timeoutMs,

        metadata:
          this.metadata,
      }
    );
  }

  /* ======================================================
   * Build
   * ====================================================== */

  build(): WorkflowDslResult {
    const validation =
      this.validate();

    const definition =
      this.buildDefinition();

    logger.info({
      message:
        "Workflow DSL built",

      workflowId:
        this.id,

      name:
        this.name,

      valid:
        validation.valid,

      steps:
        this.steps.size,
    });

    return {
      id:
        this.id,

      name:
        this.name,

      definition,

      valid:
        validation.valid,

      errors:
        validation.errors,
    };
  }
}

/* =========================================================
 * Workflow DSL Factory
 * ========================================================= */

export const createWorkflow =
  (
    config: WorkflowBuilderConfig
  ): WorkflowBuilder => {
    return new WorkflowBuilder(
      config
    );
  };

/* =========================================================
 * Workflow Parser
 * ========================================================= */

export const parseWorkflowDsl =
  (
    input: unknown
  ): WorkflowDefinition => {
    return workflowDefinitionSchema.parse(
      input
    );
  };

/* =========================================================
 * DAG Utilities
 * ========================================================= */

export const getExecutionOrder =
  (
    workflow: WorkflowDefinition
  ): string[] => {
    const graph =
      new Graph({
        directed: true,
      });

    for (const step of workflow.steps) {
      graph.setNode(
        step.id
      );

      for (const dependency of step.dependsOn) {
        graph.setEdge(
          dependency,
          step.id
        );
      }
    }

    return alg.topsort(
      graph
    );
  };

export const getRootSteps =
  (
    workflow: WorkflowDefinition
  ): WorkflowStep[] => {
    return workflow.steps.filter(
      (
        step
      ) =>
        step.dependsOn
          .length === 0
    );
  };

export const getLeafSteps =
  (
    workflow: WorkflowDefinition
  ): WorkflowStep[] => {
    const dependedOn =
      new Set<
        string
      >();

    for (const step of workflow.steps) {
      for (const dependency of step.dependsOn) {
        dependedOn.add(
          dependency
        );
      }
    }

    return workflow.steps.filter(
      (
        step
      ) =>
        !dependedOn.has(
          step.id
        )
    );
  };

/* =========================================================
 * Serialization
 * ========================================================= */

export const serializeWorkflow =
  (
    workflow: WorkflowDefinition
  ): string => {
    return JSON.stringify(
      workflow,
      null,
      2
    );
  };

export const deserializeWorkflow =
  (
    value: string
  ): WorkflowDefinition => {
    return parseWorkflowDsl(
      JSON.parse(
        value
      )
    );
  };

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  WorkflowBuilder,

  createWorkflow,

  parseWorkflowDsl,

  getExecutionOrder,

  getRootSteps,

  getLeafSteps,

  serializeWorkflow,

  deserializeWorkflow,
};