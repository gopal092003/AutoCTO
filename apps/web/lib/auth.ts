import type {
  DefaultSession,
  NextAuthOptions
} from "next-auth";

import GitHubProvider from "next-auth/providers/github";

import CredentialsProvider from "next-auth/providers/credentials";

import { randomUUID } from "crypto";

import pino from "pino";

const logger = pino({
  name: "autocto-web-auth",

  level:
    process.env.LOG_LEVEL ?? "info"
});

export enum AutoCTOUserRole {
  ADMIN = "ADMIN",

  OPERATOR = "OPERATOR",

  REVIEWER = "REVIEWER",

  AUDITOR = "AUDITOR",

  VIEWER = "VIEWER"
}

export interface AutoCTOSessionUser
  extends DefaultSession["user"] {
  readonly id: string;

  readonly role: AutoCTOUserRole;

  readonly deterministicSessionId: string;

  readonly governanceValidated: boolean;
}

declare module "next-auth" {
  interface Session {
    readonly user: AutoCTOSessionUser;
  }

  interface User {
    readonly id: string;

    readonly role: AutoCTOUserRole;

    readonly deterministicSessionId: string;

    readonly governanceValidated: boolean;
  }
}

declare module "next-auth/jwt" {
  interface JWT {
    readonly id: string;

    readonly role: AutoCTOUserRole;

    readonly deterministicSessionId: string;

    readonly governanceValidated: boolean;
  }
}

function resolveGovernanceValidation():
  boolean {
  return (
    process.env.AUTOCTO_GOVERNANCE_MODE !==
    "disabled"
  );
}

function createDeterministicSessionId():
  string {
  return [
    "session",

    Date.now().toString(),

    randomUUID()
  ].join("_");
}

export const authOptions: NextAuthOptions =
  {
    debug:
      process.env.NODE_ENV ===
      "development",

    secret:
      process.env.NEXTAUTH_SECRET,

    session: {
      strategy: "jwt",

      maxAge:
        60 *
        60 *
        8,

      updateAge:
        60 *
        15
    },

    pages: {
      signIn: "/auth/signin",

      error: "/auth/error"
    },

    providers: [
      GitHubProvider({
        clientId:
          process.env.GITHUB_CLIENT_ID ??
          "",

        clientSecret:
          process.env.GITHUB_CLIENT_SECRET ??
          ""
      }),

      CredentialsProvider({
        name:
          "AutoCTO Credentials",

        credentials: {
          email: {
            label: "Email",

            type: "email"
          },

          password: {
            label: "Password",

            type: "password"
          }
        },

        async authorize(
          credentials
        ) {
          logger.info({
            event:
              "auth.credentials.authorize.started",

            email:
              credentials?.email
          });

          if (
            !credentials?.email ||
            !credentials.password
          ) {
            logger.warn({
              event:
                "auth.credentials.authorize.invalid_input"
            });

            return null;
          }

          /**
           * Placeholder deterministic credential validation.
           *
           * Replace with:
           * - database lookup
           * - SSO provider
           * - RBAC service
           * - audit-backed identity validation
           */

          const deterministicSessionId =
            createDeterministicSessionId();

          const governanceValidated =
            resolveGovernanceValidation();

          const user = {
            id: randomUUID(),

            name:
              credentials.email.split(
                "@"
              )[0],

            email:
              credentials.email,

            role:
              AutoCTOUserRole.ADMIN,

            deterministicSessionId,

            governanceValidated
          };

          logger.info({
            event:
              "auth.credentials.authorize.completed",

            userId: user.id,

            deterministicSessionId,

            governanceValidated
          });

          return user;
        }
      })
    ],

    callbacks: {
      async jwt({
        token,
        user
      }) {
        if (user) {
          token.id = user.id;

          token.role = user.role;

          token.deterministicSessionId =
            user.deterministicSessionId;

          token.governanceValidated =
            user.governanceValidated;
        }

        return token;
      },

      async session({
        session,
        token
      }) {
        session.user = {
          ...session.user,

          id: token.id,

          role:
            token.role,

          deterministicSessionId:
            token.deterministicSessionId,

          governanceValidated:
            token.governanceValidated
        };

        return session;
      },

      async signIn({
        user,
        account
      }) {
        logger.info({
          event:
            "auth.signin.attempt",

          userId: user.id,

          provider:
            account?.provider
        });

        /**
         * Governance gate.
         * Prevent non-governed access.
         */

        if (
          !user.governanceValidated
        ) {
          logger.error({
            event:
              "auth.signin.governance_blocked",

            userId: user.id
          });

          return false;
        }

        return true;
      }
    },

    events: {
      async signIn(message) {
        logger.info({
          event:
            "auth.event.signin",

          userId:
            message.user.id,

          provider:
            message.account?.provider
        });
      },

      async signOut(message) {
        logger.info({
          event:
            "auth.event.signout",

          sessionToken:
            message.session?.sessionToken
        });
      },

      async session(message) {
        logger.debug({
          event:
            "auth.event.session",

          userId:
            message.session?.user?.id
        });
      }
    }
  };

export function assertAuthenticatedSession(
  session:
    | {
        readonly user?: AutoCTOSessionUser;
      }
    | null
    | undefined
): asserts session is {
  readonly user: AutoCTOSessionUser;
} {
  if (!session?.user) {
    throw new Error(
      "Unauthenticated session."
    );
  }

  if (
    !session.user
      .governanceValidated
  ) {
    throw new Error(
      "Governance validation failed."
    );
  }
}

export function hasRole(
  session:
    | {
        readonly user?: AutoCTOSessionUser;
      }
    | null
    | undefined,

  allowedRoles:
    readonly AutoCTOUserRole[]
): boolean {
  if (!session?.user) {
    return false;
  }

  return allowedRoles.includes(
    session.user.role
  );
}

export function createAuditAuthMetadata(
  session:
    | {
        readonly user?: AutoCTOSessionUser;
      }
    | null
    | undefined
): Record<
  string,
  string | boolean
> {
  return {
    authenticated:
      Boolean(session?.user),

    governanceValidated:
      Boolean(
        session?.user
          ?.governanceValidated
      ),

    userId:
      session?.user?.id ??
      "unknown",

    role:
      session?.user?.role ??
      "unknown",

    deterministicSessionId:
      session?.user
        ?.deterministicSessionId ??
      "unknown"
  };
}