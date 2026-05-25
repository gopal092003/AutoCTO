/* =========================================================
 * AutoCTO Session Management
 * ========================================================= */

import crypto from "node:crypto";

import type {
  Request,
  Response,
} from "express";

import {
  logger,
} from "@autocto/logger";

import {
  trackSecurityEvent,
} from "@autocto/telemetry";

import {
  hashApiKey,
  safeEqual,
} from "@autocto/security/src/crypto";

import type {
  AuthJwtPayload,
} from "./jwt";

/* =========================================================
 * Environment
 * ========================================================= */

const SESSION_COOKIE_NAME =
  process.env
    .SESSION_COOKIE_NAME ??
  "autocto.sid";

const SESSION_TTL_MS =
  Number(
    process.env
      .SESSION_TTL_MS ??
      1000 *
        60 *
        60 *
        24 *
        7
  );

const SECURE_COOKIES =
  process.env
    .SECURE_COOKIES ===
  "true";

/* =========================================================
 * Types
 * ========================================================= */

export interface Session {
  id: string;

  userId: string;

  organizationId?: string;

  createdAt: Date;

  updatedAt: Date;

  expiresAt: Date;

  ipAddress?: string;

  userAgent?: string;

  metadata?: Record<
    string,
    unknown
  >;
}

export interface SessionStore {
  get: (
    sessionId: string
  ) => Promise<
    Session | null
  >;

  set: (
    session: Session
  ) => Promise<void>;

  delete: (
    sessionId: string
  ) => Promise<void>;

  deleteByUserId?: (
    userId: string
  ) => Promise<void>;

  touch?: (
    sessionId: string
  ) => Promise<void>;
}

export interface CreateSessionInput {
  userId: string;

  organizationId?: string;

  ipAddress?: string;

  userAgent?: string;

  metadata?: Record<
    string,
    unknown
  >;
}

/* =========================================================
 * In-Memory Session Store
 * ========================================================= */

const memoryStore =
  new Map<
    string,
    Session
  >();

export const inMemorySessionStore: SessionStore =
  {
    async get(
      sessionId
    ) {
      const session =
        memoryStore.get(
          sessionId
        );

      if (!session) {
        return null;
      }

      if (
        session.expiresAt.getTime() <
        Date.now()
      ) {
        memoryStore.delete(
          sessionId
        );

        return null;
      }

      return session;
    },

    async set(
      session
    ) {
      memoryStore.set(
        session.id,
        session
      );
    },

    async delete(
      sessionId
    ) {
      memoryStore.delete(
        sessionId
      );
    },

    async deleteByUserId(
      userId
    ) {
      for (const [
        key,
        value,
      ] of memoryStore.entries()) {
        if (
          value.userId ===
          userId
        ) {
          memoryStore.delete(
            key
          );
        }
      }
    },

    async touch(
      sessionId
    ) {
      const session =
        memoryStore.get(
          sessionId
        );

      if (!session) {
        return;
      }

      session.updatedAt =
        new Date();

      session.expiresAt =
        new Date(
          Date.now() +
            SESSION_TTL_MS
        );

      memoryStore.set(
        sessionId,
        session
      );
    },
  };

/* =========================================================
 * Session Helpers
 * ========================================================= */

export const generateSessionId =
  (): string => {
    return crypto
      .randomBytes(32)
      .toString(
        "base64url"
      );
  };

export const hashSessionId = (
  sessionId: string
): string => {
  return hashApiKey(
    sessionId
  );
};

/* =========================================================
 * Session Creation
 * ========================================================= */

export const createSession =
  async (
    input: CreateSessionInput,
    store: SessionStore = inMemorySessionStore
  ): Promise<Session> => {
    const now =
      new Date();

    const session: Session =
      {
        id: generateSessionId(),

        userId:
          input.userId,

        organizationId:
          input.organizationId,

        createdAt: now,

        updatedAt: now,

        expiresAt:
          new Date(
            now.getTime() +
              SESSION_TTL_MS
          ),

        ipAddress:
          input.ipAddress,

        userAgent:
          input.userAgent,

        metadata:
          input.metadata,
      };

    await store.set(
      session
    );

    logger.info({
      message:
        "Session created",

      sessionId:
        hashSessionId(
          session.id
        ),

      userId:
        session.userId,
    });

    return session;
  };

/* =========================================================
 * Session Validation
 * ========================================================= */

export const validateSession =
  async (
    sessionId: string,
    store: SessionStore = inMemorySessionStore
  ): Promise<
    Session | null
  > => {
    const session =
      await store.get(
        sessionId
      );

    if (!session) {
      trackSecurityEvent(
        "invalid_session_access",
        "MEDIUM"
      );

      return null;
    }

    if (
      session.expiresAt.getTime() <
      Date.now()
    ) {
      await store.delete(
        sessionId
      );

      trackSecurityEvent(
        "expired_session_access",
        "LOW"
      );

      return null;
    }

    if (
      store.touch
    ) {
      await store.touch(
        sessionId
      );
    }

    return session;
  };

/* =========================================================
 * Session Revocation
 * ========================================================= */

export const revokeSession =
  async (
    sessionId: string,
    store: SessionStore = inMemorySessionStore
  ): Promise<void> => {
    await store.delete(
      sessionId
    );

    logger.info({
      message:
        "Session revoked",

      sessionId:
        hashSessionId(
          sessionId
        ),
    });
  };

export const revokeUserSessions =
  async (
    userId: string,
    store: SessionStore = inMemorySessionStore
  ): Promise<void> => {
    if (
      !store.deleteByUserId
    ) {
      return;
    }

    await store.deleteByUserId(
      userId
    );

    logger.info({
      message:
        "All user sessions revoked",

      userId,
    });
  };

/* =========================================================
 * Cookie Helpers
 * ========================================================= */

export const setSessionCookie =
  (
    response: Response,
    sessionId: string
  ): void => {
    response.cookie(
      SESSION_COOKIE_NAME,
      sessionId,
      {
        httpOnly: true,

        secure:
          SECURE_COOKIES,

        sameSite:
          "strict",

        maxAge:
          SESSION_TTL_MS,

        path: "/",
      }
    );
  };

export const clearSessionCookie =
  (
    response: Response
  ): void => {
    response.clearCookie(
      SESSION_COOKIE_NAME,
      {
        httpOnly: true,

        secure:
          SECURE_COOKIES,

        sameSite:
          "strict",

        path: "/",
      }
    );
  };

export const extractSessionId =
  (
    request: Request
  ): string | null => {
    const cookie =
      request.cookies?.[
        SESSION_COOKIE_NAME
      ];

    if (
      typeof cookie !==
      "string"
    ) {
      return null;
    }

    return cookie;
  };

/* =========================================================
 * Session Context
 * ========================================================= */

export interface SessionContext {
  session: Session;

  jwt?: AuthJwtPayload;
}

export const createSessionContext =
  (
    session: Session,
    jwt?: AuthJwtPayload
  ): SessionContext => {
    return {
      session,

      jwt,
    };
  };

/* =========================================================
 * Fingerprint Validation
 * ========================================================= */

export const validateSessionFingerprint =
  (
    session: Session,
    request: Request
  ): boolean => {
    const currentIp =
      request.ip;

    const currentAgent =
      request.headers[
        "user-agent"
      ];

    if (
      session.ipAddress &&
      !safeEqual(
        session.ipAddress,
        currentIp
      )
    ) {
      trackSecurityEvent(
        "session_ip_mismatch",
        "HIGH"
      );

      return false;
    }

    if (
      session.userAgent &&
      currentAgent &&
      !safeEqual(
        session.userAgent,
        currentAgent
      )
    ) {
      trackSecurityEvent(
        "session_user_agent_mismatch",
        "MEDIUM"
      );

      return false;
    }

    return true;
  };

/* =========================================================
 * Cleanup Expired Sessions
 * ========================================================= */

export const cleanupExpiredSessions =
  async (
    store: SessionStore = inMemorySessionStore
  ): Promise<number> => {
    let removed = 0;

    for (const [
      sessionId,
      session,
    ] of memoryStore.entries()) {
      if (
        session.expiresAt.getTime() <
        Date.now()
      ) {
        memoryStore.delete(
          sessionId
        );

        removed++;
      }
    }

    logger.info({
      message:
        "Expired sessions cleaned",

      removed,
    });

    return removed;
  };

/* =========================================================
 * Session Metrics
 * ========================================================= */

export const getActiveSessionCount =
  (): number => {
    return memoryStore.size;
  };

export const getUserSessionCount =
  (
    userId: string
  ): number => {
    let count = 0;

    for (const session of memoryStore.values()) {
      if (
        session.userId ===
        userId
      ) {
        count++;
      }
    }

    return count;
  };

/* =========================================================
 * Session Serialization
 * ========================================================= */

export const serializeSession =
  (
    session: Session
  ): Record<
    string,
    unknown
  > => {
    return {
      id: hashSessionId(
        session.id
      ),

      userId:
        session.userId,

      organizationId:
        session.organizationId,

      createdAt:
        session.createdAt.toISOString(),

      updatedAt:
        session.updatedAt.toISOString(),

      expiresAt:
        session.expiresAt.toISOString(),
    };
  };

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  createSession,

  validateSession,

  revokeSession,

  revokeUserSessions,

  setSessionCookie,

  clearSessionCookie,

  extractSessionId,

  createSessionContext,

  validateSessionFingerprint,

  cleanupExpiredSessions,

  getActiveSessionCount,

  getUserSessionCount,
};