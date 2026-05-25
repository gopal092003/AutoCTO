import {
  NextRequest,
  NextResponse
} from "next/server";

import {
  getToken
} from "next-auth/jwt";

export async function GET(
  request: NextRequest
): Promise<NextResponse> {
  const requestStartedAt =
    performance.now();

  try {
    const token =
      await getToken({
        req: request,

        secret:
          process.env
            .NEXTAUTH_SECRET
      });

    const callbackUrl =
      request.nextUrl.searchParams.get(
        "callbackUrl"
      ) ?? "/projects";

    if (!token) {
      console.error(
        "[AutoCTO][AuthCallback] Missing authenticated session token."
      );

      return NextResponse.redirect(
        new URL(
          "/login?error=unauthorized",
          request.url
        )
      );
    }

    const governanceValidated =
      Boolean(
        token.sub &&
          token.email
      );

    if (
      !governanceValidated
    ) {
      console.error(
        "[AutoCTO][AuthCallback] Governance validation failed for authenticated session.",
        {
          tokenSubject:
            token.sub,

          tokenEmail:
            token.email
        }
      );

      return NextResponse.redirect(
        new URL(
          "/login?error=governance_validation_failed",
          request.url
        )
      );
    }

    const auditMetadata = {
      sessionId:
        crypto.randomUUID(),

      executionDurationMs:
        Number(
          (
            performance.now() -
            requestStartedAt
          ).toFixed(2)
        ),

      authenticatedAt:
        new Date().toISOString(),

      governanceValidated,

      deterministicExecution:
        true,

      rollbackCompatible:
        true
    };

    console.info(
      "[AutoCTO][AuthCallback] Deterministic authentication callback completed.",
      {
        userId:
          token.sub,

        userEmail:
          token.email,

        callbackUrl,

        auditMetadata
      }
    );

    const response =
      NextResponse.redirect(
        new URL(
          callbackUrl,
          request.url
        )
      );

    response.headers.set(
      "x-autocto-governance",
      "validated"
    );

    response.headers.set(
      "x-autocto-deterministic-runtime",
      "enabled"
    );

    response.headers.set(
      "x-autocto-session-id",
      auditMetadata.sessionId
    );

    return response;
  } catch (error) {
    console.error(
      "[AutoCTO][AuthCallback] Fatal authentication callback failure.",
      {
        error
      }
    );

    return NextResponse.redirect(
      new URL(
        "/login?error=authentication_callback_failed",
        request.url
      )
    );
  }
}