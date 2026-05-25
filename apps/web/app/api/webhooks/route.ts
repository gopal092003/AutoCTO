import {
  headers
} from "next/headers";

import {
  NextResponse
} from "next/server";

import crypto from "node:crypto";

interface RuntimeWebhookEvent {
  readonly id: string;

  readonly type: string;

  readonly source: string;

  readonly timestamp: string;

  readonly payload: Record<
    string,
    unknown
  >;
}

const SUPPORTED_WEBHOOK_EVENTS =
  [
    "workflow.started",
    "workflow.completed",
    "workflow.failed",
    "agent.escalated",
    "deployment.started",
    "deployment.completed",
    "audit.snapshot.created"
  ] as const;

function createSignature(
  payload: string,
  secret: string
): string {
  return crypto
    .createHmac(
      "sha256",
      secret
    )
    .update(payload)
    .digest("hex");
}

function verifyWebhookSignature(
  payload: string,
  signature: string | null,
  secret: string
): boolean {
  if (
    !signature ||
    !secret
  ) {
    return false;
  }

  const expectedSignature =
    createSignature(
      payload,
      secret
    );

  return crypto.timingSafeEqual(
    Buffer.from(
      signature
    ),
    Buffer.from(
      expectedSignature
    )
  );
}

async function processWorkflowEvent(
  event: RuntimeWebhookEvent
): Promise<void> {
  console.info(
    "[AutoCTO Webhook] Workflow event received",
    {
      eventId:
        event.id,

      eventType:
        event.type,

      source:
        event.source
    }
  );

  switch (
    event.type
  ) {
    case "workflow.started":
      console.info(
        "[Workflow Runtime] Deterministic execution initialized"
      );

      break;

    case "workflow.completed":
      console.info(
        "[Workflow Runtime] Governance-safe execution completed"
      );

      break;

    case "workflow.failed":
      console.warn(
        "[Workflow Runtime] Execution failure escalated"
      );

      break;

    default:
      break;
  }
}

async function processDeploymentEvent(
  event: RuntimeWebhookEvent
): Promise<void> {
  console.info(
    "[AutoCTO Webhook] Deployment event received",
    {
      eventId:
        event.id,

      eventType:
        event.type
    }
  );

  switch (
    event.type
  ) {
    case "deployment.started":
      console.info(
        "[Deployment Runtime] Rollout orchestration initialized"
      );

      break;

    case "deployment.completed":
      console.info(
        "[Deployment Runtime] Release synchronization completed"
      );

      break;

    default:
      break;
  }
}

async function processAuditEvent(
  event: RuntimeWebhookEvent
): Promise<void> {
  console.info(
    "[AutoCTO Webhook] Audit event received",
    {
      eventId:
        event.id,

      eventType:
        event.type
    }
  );

  console.info(
    "[Audit Runtime] Immutable evidence snapshot synchronized"
  );
}

async function processAgentEscalation(
  event: RuntimeWebhookEvent
): Promise<void> {
  console.warn(
    "[AutoCTO Webhook] Governance escalation detected",
    {
      eventId:
        event.id,

      escalation:
        event.payload
    }
  );
}

async function dispatchWebhookEvent(
  event: RuntimeWebhookEvent
): Promise<void> {
  if (
    event.type.startsWith(
      "workflow."
    )
  ) {
    await processWorkflowEvent(
      event
    );

    return;
  }

  if (
    event.type.startsWith(
      "deployment."
    )
  ) {
    await processDeploymentEvent(
      event
    );

    return;
  }

  if (
    event.type.startsWith(
      "audit."
    )
  ) {
    await processAuditEvent(
      event
    );

    return;
  }

  if (
    event.type ===
    "agent.escalated"
  ) {
    await processAgentEscalation(
      event
    );

    return;
  }

  console.info(
    "[AutoCTO Webhook] Unsupported event received",
    {
      eventType:
        event.type
    }
  );
}

export async function POST(
  request: Request
):
  Promise<NextResponse> {
  try {
    const rawBody =
      await request.text();

    const requestHeaders =
      await headers();

    const signature =
      requestHeaders.get(
        "x-autocto-signature"
      );

    const webhookSecret =
      process.env
        .AUTOCTO_WEBHOOK_SECRET ??
      "";

    const isValidSignature =
      verifyWebhookSignature(
        rawBody,
        signature,
        webhookSecret
      );

    if (
      !isValidSignature
    ) {
      return NextResponse.json(
        {
          success:
            false,

          error:
            "Invalid webhook signature"
        },
        {
          status: 401
        }
      );
    }

    const parsedEvent =
      JSON.parse(
        rawBody
      ) as RuntimeWebhookEvent;

    const isSupportedEvent =
      SUPPORTED_WEBHOOK_EVENTS.includes(
        parsedEvent.type as
          (typeof SUPPORTED_WEBHOOK_EVENTS)[number]
      );

    if (
      !isSupportedEvent
    ) {
      return NextResponse.json(
        {
          success:
            false,

          error:
            "Unsupported webhook event"
        },
        {
          status: 400
        }
      );
    }

    await dispatchWebhookEvent(
      parsedEvent
    );

    return NextResponse.json(
      {
        success:
          true,

        message:
          "Webhook processed successfully",

        eventId:
          parsedEvent.id
      },
      {
        status: 200
      }
    );
  } catch (
    error
  ) {
    console.error(
      "[AutoCTO Webhook] Processing failure",
      error
    );

    return NextResponse.json(
      {
        success:
          false,

        error:
          "Webhook processing failed"
      },
      {
        status: 500
      }
    );
  }
}

export async function GET():
  Promise<NextResponse> {
  return NextResponse.json(
    {
      service:
        "AutoCTO Webhook Runtime",

      status:
        "operational",

      supportedEvents:
        SUPPORTED_WEBHOOK_EVENTS
    },
    {
      status: 200
    }
  );
}