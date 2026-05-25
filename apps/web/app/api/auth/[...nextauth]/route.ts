import NextAuth, {
  type AuthOptions
} from "next-auth";

import GitHubProvider from "next-auth/providers/github";

import CredentialsProvider from "next-auth/providers/credentials";

interface ExtendedSessionUser {
  readonly id: string;

  readonly email: string;

  readonly name: string;

  readonly role: string;

  readonly image?: string | null;
}

declare module "next-auth" {
  interface Session {
    user: ExtendedSessionUser;
  }

  interface User
    extends ExtendedSessionUser {}
}

declare module "next-auth/jwt" {
  interface JWT {
    id?: string;

    role?: string;
  }
}

const DEMO_USERS = [
  {
    id:
      "usr_ceo_agent",

    email:
      "ceo@autocto.dev",

    password:
      "autocto-demo",

    name:
      "CEO Agent Operator",

    role:
      "SUPER_ADMIN"
  },

  {
    id:
      "usr_engineer_agent",

    email:
      "engineer@autocto.dev",

    password:
      "autocto-demo",

    name:
      "Engineer Runtime Operator",

    role:
      "ENGINEER"
  },

  {
    id:
      "usr_reviewer_agent",

    email:
      "reviewer@autocto.dev",

    password:
      "autocto-demo",

    name:
      "Reviewer Governance Operator",

    role:
      "REVIEWER"
  }
] as const;

export const authOptions:
  AuthOptions = {
    secret:
      process.env.NEXTAUTH_SECRET,

    session:
      {
        strategy:
          "jwt"
      },

    debug:
      process.env.NODE_ENV ===
      "development",

    pages:
      {
        signIn:
          "/login",

        error:
          "/login"
      },

    providers:
      [
        GitHubProvider(
          {
            clientId:
              process.env
                .GITHUB_CLIENT_ID ??
              "",

            clientSecret:
              process.env
                .GITHUB_CLIENT_SECRET ??
              "",

            allowDangerousEmailAccountLinking:
              true
          }
        ),

        CredentialsProvider(
          {
            name:
              "AutoCTO Runtime",

            credentials:
              {
                email:
                  {
                    label:
                      "Email",

                    type:
                      "email"
                  },

                password:
                  {
                    label:
                      "Password",

                    type:
                      "password"
                  }
              },

            async authorize(
              credentials
            ) {
              if (
                !credentials
                  ?.email ||
                !credentials
                  ?.password
              ) {
                return null;
              }

              const user =
                DEMO_USERS.find(
                  (
                    candidate
                  ) => {
                    return (
                      candidate.email.toLowerCase() ===
                        credentials.email.toLowerCase() &&
                      candidate.password ===
                        credentials.password
                    );
                  }
                );

              if (!user) {
                return null;
              }

              return {
                id:
                  user.id,

                email:
                  user.email,

                name:
                  user.name,

                role:
                  user.role
              };
            }
          }
        )
      ],

    callbacks:
      {
        async jwt({
          token,
          user
        }) {
          if (user) {
            token.id =
              user.id;

            token.role =
              user.role;
          }

          return token;
        },

        async session({
          session,
          token
        }) {
          if (
            session.user
          ) {
            session.user.id =
              token.id ??
              "";

            session.user.role =
              token.role ??
              "VIEWER";
          }

          return session;
        },

        async signIn({
          account,
          profile
        }) {
          if (
            account?.provider ===
              "github" &&
            !profile?.email
          ) {
            return false;
          }

          return true;
        }
      },

    events:
      {
        async signIn({
          user,
          account
        }) {
          console.info(
            "[AutoCTO Auth] Sign-in success",
            {
              userId:
                user.id,

              provider:
                account?.provider
            }
          );
        },

        async signOut({
          token
        }) {
          console.info(
            "[AutoCTO Auth] Session terminated",
            {
              userId:
                token?.id
            }
          );
        }
      }
  };

const handler =
  NextAuth(
    authOptions
  );

export {
  handler as GET,
  handler as POST
};