/* =========================================================
 * AutoCTO JWT Utilities
 * ========================================================= */

import {
  SignJWT,
  jwtVerify,
  decodeJwt,
  errors,
  type JWTPayload,
} from "jose";

import {
  logger,
} from "@autocto/logger";

import {
  trackSecurityEvent,
} from "@autocto/telemetry";

import {
  safeEqual,
} from "@autocto/security/src/crypto";

/* =========================================================
 * Environment
 * ========================================================= */

const JWT_SECRET =
  process.env.JWT_SECRET ??
  "change-this-secret";

const JWT_ISSUER =
  process.env.JWT_ISSUER ??
  "autocto";

const JWT_AUDIENCE =
  process.env.JWT_AUDIENCE ??
  "autocto-users";

const ACCESS_TOKEN_TTL =
  process.env
    .ACCESS_TOKEN_TTL ??
  "1d";

const REFRESH_TOKEN_TTL =
  process.env
    .REFRESH_TOKEN_TTL ??
  "30d";

/* =========================================================
 * Constants
 * ========================================================= */

const JWT_SECRET_KEY =
  new TextEncoder().encode(
    JWT_SECRET
  );

/* =========================================================
 * Types
 * ========================================================= */

export interface AuthJwtPayload
  extends JWTPayload {
  userId: string;

  email: string;

  organizationId?: string;

  roles?: string[];

  permissions?: string[];

  sessionId?: string;

  tokenType?:
    | "access"
    | "refresh";
}

export interface JwtTokenPair {
  accessToken: string;

  refreshToken: string;

  expiresIn: string;
}

export interface VerifyJwtResult {
  valid: boolean;

  payload?: AuthJwtPayload;

  error?: string;
}

/* =========================================================
 * JWT Creation
 * ========================================================= */

export const createAccessToken =
  async (
    payload: Omit<
      AuthJwtPayload,
      "tokenType"
    >
  ): Promise<string> => {
    return new SignJWT({
      ...payload,

      tokenType:
        "access",
    })
      .setProtectedHeader({
        alg: "HS256",

        typ: "JWT",
      })
      .setIssuer(
        JWT_ISSUER
      )
      .setAudience(
        JWT_AUDIENCE
      )
      .setIssuedAt()
      .setExpirationTime(
        ACCESS_TOKEN_TTL
      )
      .sign(
        JWT_SECRET_KEY
      );
  };

export const createRefreshToken =
  async (
    payload: Omit<
      AuthJwtPayload,
      "tokenType"
    >
  ): Promise<string> => {
    return new SignJWT({
      ...payload,

      tokenType:
        "refresh",
    })
      .setProtectedHeader({
        alg: "HS256",

        typ: "JWT",
      })
      .setIssuer(
        JWT_ISSUER
      )
      .setAudience(
        JWT_AUDIENCE
      )
      .setIssuedAt()
      .setExpirationTime(
        REFRESH_TOKEN_TTL
      )
      .sign(
        JWT_SECRET_KEY
      );
  };

export const createTokenPair =
  async (
    payload: Omit<
      AuthJwtPayload,
      "tokenType"
    >
  ): Promise<JwtTokenPair> => {
    const [
      accessToken,
      refreshToken,
    ] = await Promise.all([
      createAccessToken(
        payload
      ),

      createRefreshToken(
        payload
      ),
    ]);

    return {
      accessToken,

      refreshToken,

      expiresIn:
        ACCESS_TOKEN_TTL,
    };
  };

/* =========================================================
 * JWT Verification
 * ========================================================= */

export const verifyJwt =
  async (
    token: string
  ): Promise<AuthJwtPayload> => {
    try {
      const {
        payload,
      } = await jwtVerify(
        token,
        JWT_SECRET_KEY,
        {
          issuer:
            JWT_ISSUER,

          audience:
            JWT_AUDIENCE,
        }
      );

      return payload as AuthJwtPayload;
    } catch (error) {
      trackSecurityEvent(
        "jwt_verification_failed",
        "HIGH"
      );

      if (
        error instanceof
        errors.JWTExpired
      ) {
        throw new Error(
          "Token expired"
        );
      }

      if (
        error instanceof
        errors.JWTInvalid
      ) {
        throw new Error(
          "Invalid token"
        );
      }

      logger.warn({
        message:
          "JWT verification failed",

        error,
      });

      throw new Error(
        "Unauthorized"
      );
    }
  };

export const safeVerifyJwt =
  async (
    token: string
  ): Promise<VerifyJwtResult> => {
    try {
      const payload =
        await verifyJwt(
          token
        );

      return {
        valid: true,

        payload,
      };
    } catch (error) {
      return {
        valid: false,

        error:
          error instanceof
          Error
            ? error.message
            : "Unknown JWT verification error",
      };
    }
  };

/* =========================================================
 * JWT Decoding
 * ========================================================= */

export const decodeToken = (
  token: string
): AuthJwtPayload | null => {
  try {
    return decodeJwt(
      token
    ) as AuthJwtPayload;
  } catch {
    return null;
  }
};

/* =========================================================
 * Token Expiration
 * ========================================================= */

export const isTokenExpired =
  (
    token: string
  ): boolean => {
    const decoded =
      decodeToken(
        token
      );

    if (
      !decoded?.exp
    ) {
      return true;
    }

    return (
      decoded.exp * 1000 <
      Date.now()
    );
  };

export const getTokenExpiry =
  (
    token: string
  ): Date | null => {
    const decoded =
      decodeToken(
        token
      );

    if (
      !decoded?.exp
    ) {
      return null;
    }

    return new Date(
      decoded.exp * 1000
    );
  };

/* =========================================================
 * Token Type Validation
 * ========================================================= */

export const isAccessToken =
  (
    payload: AuthJwtPayload
  ): boolean => {
    return (
      payload.tokenType ===
      "access"
    );
  };

export const isRefreshToken =
  (
    payload: AuthJwtPayload
  ): boolean => {
    return (
      payload.tokenType ===
      "refresh"
    );
  };

/* =========================================================
 * Authorization Helpers
 * ========================================================= */

export const hasRole = (
  payload: AuthJwtPayload,
  role: string
): boolean => {
  return (
    payload.roles?.includes(
      role
    ) ?? false
  );
};

export const hasPermission =
  (
    payload: AuthJwtPayload,
    permission: string
  ): boolean => {
    return (
      payload.permissions?.includes(
        permission
      ) ?? false
    );
  };

export const hasAnyRole = (
  payload: AuthJwtPayload,
  roles: string[]
): boolean => {
  return roles.some(
    (role) =>
      hasRole(
        payload,
        role
      )
  );
};

export const hasAnyPermission =
  (
    payload: AuthJwtPayload,
    permissions: string[]
  ): boolean => {
    return permissions.some(
      (
        permission
      ) =>
        hasPermission(
          payload,
          permission
        )
    );
  };

/* =========================================================
 * Session Helpers
 * ========================================================= */

export const validateSession =
  (
    payload: AuthJwtPayload,
    sessionId: string
  ): boolean => {
    if (
      !payload.sessionId
    ) {
      return false;
    }

    return safeEqual(
      payload.sessionId,
      sessionId
    );
  };

/* =========================================================
 * Bearer Token Extraction
 * ========================================================= */

export const extractBearerToken =
  (
    authorization?: string
  ): string | null => {
    if (
      !authorization
    ) {
      return null;
    }

    const [
      scheme,
      token,
    ] =
      authorization.split(
        " "
      );

    if (
      scheme !==
        "Bearer" ||
      !token
    ) {
      return null;
    }

    return token;
  };

/* =========================================================
 * Token Fingerprinting
 * ========================================================= */

export const fingerprintToken =
  async (
    token: string
  ): Promise<string> => {
    const encoder =
      new TextEncoder();

    const data =
      encoder.encode(
        token
      );

    const digest =
      await crypto.subtle.digest(
        "SHA-256",
        data
      );

    return Array.from(
      new Uint8Array(
        digest
      )
    )
      .map((byte) =>
        byte
          .toString(16)
          .padStart(
            2,
            "0"
          )
      )
      .join("")
      .slice(0, 16);
  };

/* =========================================================
 * JWT Logging
 * ========================================================= */

export const logJwtEvent = (
  event: string,
  payload?: Partial<AuthJwtPayload>
): void => {
  logger.info({
    type: "AUTH",

    event,

    userId:
      payload?.userId,

    organizationId:
      payload?.organizationId,

    sessionId:
      payload?.sessionId,
  });
};

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  createAccessToken,

  createRefreshToken,

  createTokenPair,

  verifyJwt,

  safeVerifyJwt,

  decodeToken,

  isTokenExpired,

  getTokenExpiry,

  extractBearerToken,

  hasRole,

  hasPermission,

  hasAnyRole,

  hasAnyPermission,

  validateSession,

  fingerprintToken,

  logJwtEvent,
};