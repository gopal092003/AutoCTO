# AutoCTO SDK

Official TypeScript SDK for interacting with the AutoCTO platform APIs, workflows, AI agents, deployments, realtime events, and automation pipelines.

---

## Features

- Fully typed TypeScript SDK
- Workflow execution APIs
- AI agent execution support
- Deployment management
- Realtime WebSocket subscriptions
- Typed API responses
- Retry + timeout support
- Browser + Node.js compatible
- Event-driven architecture support
- Lightweight and tree-shakeable

---

## Installation

```bash
pnpm add @autocto/sdk
```

or

```bash
npm install @autocto/sdk
```

or

```bash
yarn add @autocto/sdk
```

---

## Quick Start

```ts
import {
  createClient,
} from "@autocto/sdk";

const client =
  createClient({
    apiKey:
      process.env.AUTOCTO_API_KEY!,
  });

const projects =
  await client.projects.list();

console.log(projects);
```

---

# Configuration

## Create Client

```ts
import {
  AutoCTOClient,
} from "@autocto/sdk";

const client =
  new AutoCTOClient({
    apiKey:
      process.env.AUTOCTO_API_KEY!,

    baseUrl:
      "https://api.autocto.com",

    websocketUrl:
      "wss://ws.autocto.com",

    timeoutMs:
      30000,

    retries: 3,

    debug: true,
  });
```

---

# Authentication

All SDK requests require an API key.

```ts
const client =
  createClient({
    apiKey:
      "your-api-key",
  });
```

---

# Projects API

## List Projects

```ts
const projects =
  await client.projects.list({
    page: 1,
    limit: 10,
  });
```

---

## Get Project

```ts
const project =
  await client.projects.get(
    "project-id"
  );
```

---

## Create Project

```ts
const project =
  await client.projects.create({
    name:
      "AutoCTO",

    slug:
      "autocto",

    description:
      "AI powered automation platform",

    organizationId:
      "org-id",

    ownerId:
      "user-id",
  });
```

---

## Update Project

```ts
await client.projects.update(
  "project-id",
  {
    description:
      "Updated project description",
  }
);
```

---

## Delete Project

```ts
await client.projects.delete(
  "project-id"
);
```

---

# Workflows API

## List Workflows

```ts
const workflows =
  await client.workflows.list();
```

---

## Get Workflow

```ts
const workflow =
  await client.workflows.get(
    "workflow-id"
  );
```

---

## Create Workflow

```ts
await client.workflows.create({
  name:
    "deployment-workflow",

  projectId:
    "project-id",

  version:
    "1.0.0",

  status:
    "ACTIVE",

  definition: {
    version:
      "1.0.0",

    trigger: {
      type:
        "MANUAL",

      enabled: true,

      timezone:
        "UTC",
    },

    variables: [],

    steps: [],

    parallel: false,

    timeoutMs:
      600000,
  },
});
```

---

## Execute Workflow

```ts
const execution =
  await client.workflows.execute(
    "workflow-id",
    {
      input: {
        branch:
          "main",
      },

      priority:
        "HIGH",
    }
  );
```

---

## Workflow Executions

```ts
const executions =
  await client.workflows.executions(
    "workflow-id"
  );
```

---

# Agents API

## List Agents

```ts
const agents =
  await client.agents.list();
```

---

## Get Agent

```ts
const agent =
  await client.agents.get(
    "agent-id"
  );
```

---

## Execute Agent

```ts
const result =
  await client.agents.execute(
    "agent-id",
    {
      prompt:
        "Review this codebase for security vulnerabilities.",

      stream: false,
    }
  );

console.log(
  result.output
);
```

---

# Deployments API

## List Deployments

```ts
const deployments =
  await client.deployments.list();
```

---

## Get Deployment

```ts
const deployment =
  await client.deployments.get(
    "deployment-id"
  );
```

---

## Create Deployment

```ts
await client.deployments.create({
  projectId:
    "project-id",

  createdById:
    "user-id",

  environment:
    "production",

  version:
    "v1.0.0",

  configuration: {
    provider:
      "kubernetes",

    strategy:
      "rolling",

    autoRollback:
      true,
  },
});
```

---

## Rollback Deployment

```ts
await client.deployments.rollback(
  "deployment-id"
);
```

---

# Events API

## Publish Event

```ts
await client.eventsApi.publish({
  type:
    "deployment.completed",

  payload: {
    deploymentId:
      "deployment-id",
  },
});
```

---

# Realtime WebSocket API

## Connect

```ts
client.connect();
```

---

## Subscribe

```ts
client.subscribe({
  channel:
    "workflow.executions",
});
```

---

## Listen For Events

```ts
client.on(
  "workflow.completed",
  (payload) => {
    console.log(
      payload
    );
  }
);
```

---

## Disconnect

```ts
client.disconnect();
```

---

# Health Checks

```ts
const health =
  await client.health();

console.log(
  health.healthy
);
```

---

# Error Handling

```ts
import {
  AutoCTOError,
  ValidationError,
  AuthenticationError,
} from "@autocto/sdk";

try {
  await client.projects.list();
} catch (error) {
  if (
    error instanceof
    AuthenticationError
  ) {
    console.error(
      "Invalid API key"
    );
  }

  if (
    error instanceof
    ValidationError
  ) {
    console.error(
      error.details
    );
  }

  if (
    error instanceof
    AutoCTOError
  ) {
    console.error(
      error.message
    );
  }
}
```

---

# SDK Hooks

```ts
client.setHooks({
  onRequest: (
    request
  ) => {
    console.log(
      request.method,
      request.url
    );
  },

  onResponse: (
    response
  ) => {
    console.log(
      response.status
    );
  },

  onError: (
    error
  ) => {
    console.error(
      error
    );
  },
});
```

---

# TypeScript Support

The SDK is fully typed.

```ts
import type {
  Workflow,
  Agent,
  Deployment,
} from "@autocto/sdk";
```

---

# Browser Support

```ts
import {
  isBrowser,
} from "@autocto/sdk";

if (isBrowser()) {
  console.log(
    "Running in browser"
  );
}
```

---

# Node.js Support

```ts
import {
  isNode,
} from "@autocto/sdk";

if (isNode()) {
  console.log(
    "Running in Node.js"
  );
}
```

---

# API Response Format

```ts
type ApiResponse<T> =
  | {
      success: true;

      data: T;
    }
  | {
      success: false;

      error: {
        code: string;

        message: string;
      };
    };
```

---

# Development

## Build

```bash
pnpm build
```

---

## Lint

```bash
pnpm lint
```

---

## Test

```bash
pnpm test
```

---

# Environment Variables

```env
AUTOCTO_API_KEY=your_api_key
AUTOCTO_API_URL=https://api.autocto.com
AUTOCTO_WS_URL=wss://ws.autocto.com
```

---

# Package Exports

```ts
import {
  createClient,
  AutoCTOClient,
} from "@autocto/sdk";

import type {
  Workflow,
  Agent,
  Deployment,
} from "@autocto/sdk";
```

---

# License

UNLICENSED

---

# Repository

GitHub:

https://github.com/gopal092003/autocto

---

# Author

Gopal Gupta

https://github.com/gopal092003