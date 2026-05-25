/* =========================================================
 * AutoCTO Role-Based Access Control (RBAC)
 * ========================================================= */

import {
  logger,
} from "@autocto/logger";

import {
  trackSecurityEvent,
} from "@autocto/telemetry";

import type {
  AuthJwtPayload,
} from "./jwt";

/* =========================================================
 * Roles
 * ========================================================= */

export const ROLES = {
  SUPER_ADMIN:
    "SUPER_ADMIN",

  ADMIN: "ADMIN",

  OWNER: "OWNER",

  DEVELOPER:
    "DEVELOPER",

  OPERATOR:
    "OPERATOR",

  VIEWER: "VIEWER",

  AUDITOR:
    "AUDITOR",

  AGENT: "AGENT",
} as const;

export type Role =
  (typeof ROLES)[keyof typeof ROLES];

/* =========================================================
 * Permissions
 * ========================================================= */

export const PERMISSIONS = {
  /**
   * Organization
   */

  ORGANIZATION_READ:
    "organization:read",

  ORGANIZATION_UPDATE:
    "organization:update",

  ORGANIZATION_DELETE:
    "organization:delete",

  ORGANIZATION_MEMBERS_MANAGE:
    "organization:members:manage",

  /**
   * Projects
   */

  PROJECT_READ:
    "project:read",

  PROJECT_CREATE:
    "project:create",

  PROJECT_UPDATE:
    "project:update",

  PROJECT_DELETE:
    "project:delete",

  /**
   * Workflows
   */

  WORKFLOW_READ:
    "workflow:read",

  WORKFLOW_CREATE:
    "workflow:create",

  WORKFLOW_EXECUTE:
    "workflow:execute",

  WORKFLOW_UPDATE:
    "workflow:update",

  WORKFLOW_DELETE:
    "workflow:delete",

  /**
   * Agents
   */

  AGENT_READ:
    "agent:read",

  AGENT_CREATE:
    "agent:create",

  AGENT_EXECUTE:
    "agent:execute",

  AGENT_UPDATE:
    "agent:update",

  AGENT_DELETE:
    "agent:delete",

  /**
   * Deployments
   */

  DEPLOYMENT_READ:
    "deployment:read",

  DEPLOYMENT_CREATE:
    "deployment:create",

  DEPLOYMENT_APPROVE:
    "deployment:approve",

  DEPLOYMENT_ROLLBACK:
    "deployment:rollback",

  /**
   * Secrets & Security
   */

  SECRET_READ:
    "secret:read",

  SECRET_CREATE:
    "secret:create",

  SECRET_UPDATE:
    "secret:update",

  SECRET_DELETE:
    "secret:delete",

  POLICY_MANAGE:
    "policy:manage",

  /**
   * Billing
   */

  BILLING_READ:
    "billing:read",

  BILLING_MANAGE:
    "billing:manage",

  /**
   * Audit & Telemetry
   */

  AUDIT_READ:
    "audit:read",

  TELEMETRY_READ:
    "telemetry:read",

  /**
   * System
   */

  SYSTEM_ADMIN:
    "system:admin",
} as const;

export type Permission =
  (typeof PERMISSIONS)[keyof typeof PERMISSIONS];

/* =========================================================
 * Role Permission Mapping
 * ========================================================= */

export const ROLE_PERMISSIONS: Record<
  Role,
  Permission[]
> = {
  SUPER_ADMIN:
    Object.values(
      PERMISSIONS
    ),

  ADMIN: [
    PERMISSIONS.ORGANIZATION_READ,
    PERMISSIONS.ORGANIZATION_UPDATE,
    PERMISSIONS.ORGANIZATION_MEMBERS_MANAGE,

    PERMISSIONS.PROJECT_READ,
    PERMISSIONS.PROJECT_CREATE,
    PERMISSIONS.PROJECT_UPDATE,
    PERMISSIONS.PROJECT_DELETE,

    PERMISSIONS.WORKFLOW_READ,
    PERMISSIONS.WORKFLOW_CREATE,
    PERMISSIONS.WORKFLOW_EXECUTE,
    PERMISSIONS.WORKFLOW_UPDATE,
    PERMISSIONS.WORKFLOW_DELETE,

    PERMISSIONS.AGENT_READ,
    PERMISSIONS.AGENT_CREATE,
    PERMISSIONS.AGENT_EXECUTE,
    PERMISSIONS.AGENT_UPDATE,
    PERMISSIONS.AGENT_DELETE,

    PERMISSIONS.DEPLOYMENT_READ,
    PERMISSIONS.DEPLOYMENT_CREATE,
    PERMISSIONS.DEPLOYMENT_APPROVE,
    PERMISSIONS.DEPLOYMENT_ROLLBACK,

    PERMISSIONS.SECRET_READ,
    PERMISSIONS.SECRET_CREATE,
    PERMISSIONS.SECRET_UPDATE,
    PERMISSIONS.SECRET_DELETE,

    PERMISSIONS.AUDIT_READ,
    PERMISSIONS.TELEMETRY_READ,

    PERMISSIONS.POLICY_MANAGE,
  ],

  OWNER: [
    PERMISSIONS.ORGANIZATION_READ,
    PERMISSIONS.ORGANIZATION_UPDATE,

    PERMISSIONS.PROJECT_READ,
    PERMISSIONS.PROJECT_CREATE,
    PERMISSIONS.PROJECT_UPDATE,
    PERMISSIONS.PROJECT_DELETE,

    PERMISSIONS.WORKFLOW_READ,
    PERMISSIONS.WORKFLOW_CREATE,
    PERMISSIONS.WORKFLOW_EXECUTE,
    PERMISSIONS.WORKFLOW_UPDATE,

    PERMISSIONS.AGENT_READ,
    PERMISSIONS.AGENT_CREATE,
    PERMISSIONS.AGENT_EXECUTE,

    PERMISSIONS.DEPLOYMENT_READ,
    PERMISSIONS.DEPLOYMENT_CREATE,
    PERMISSIONS.DEPLOYMENT_APPROVE,

    PERMISSIONS.SECRET_READ,
    PERMISSIONS.SECRET_CREATE,

    PERMISSIONS.BILLING_READ,

    PERMISSIONS.AUDIT_READ,
    PERMISSIONS.TELEMETRY_READ,
  ],

  DEVELOPER: [
    PERMISSIONS.PROJECT_READ,

    PERMISSIONS.WORKFLOW_READ,
    PERMISSIONS.WORKFLOW_CREATE,
    PERMISSIONS.WORKFLOW_EXECUTE,
    PERMISSIONS.WORKFLOW_UPDATE,

    PERMISSIONS.AGENT_READ,
    PERMISSIONS.AGENT_CREATE,
    PERMISSIONS.AGENT_EXECUTE,

    PERMISSIONS.DEPLOYMENT_READ,
    PERMISSIONS.DEPLOYMENT_CREATE,

    PERMISSIONS.SECRET_READ,

    PERMISSIONS.TELEMETRY_READ,
  ],

  OPERATOR: [
    PERMISSIONS.PROJECT_READ,

    PERMISSIONS.WORKFLOW_READ,
    PERMISSIONS.WORKFLOW_EXECUTE,

    PERMISSIONS.AGENT_READ,
    PERMISSIONS.AGENT_EXECUTE,

    PERMISSIONS.DEPLOYMENT_READ,
    PERMISSIONS.DEPLOYMENT_CREATE,
    PERMISSIONS.DEPLOYMENT_ROLLBACK,

    PERMISSIONS.AUDIT_READ,

    PERMISSIONS.TELEMETRY_READ,
  ],

  VIEWER: [
    PERMISSIONS.ORGANIZATION_READ,

    PERMISSIONS.PROJECT_READ,

    PERMISSIONS.WORKFLOW_READ,

    PERMISSIONS.AGENT_READ,

    PERMISSIONS.DEPLOYMENT_READ,

    PERMISSIONS.TELEMETRY_READ,
  ],

  AUDITOR: [
    PERMISSIONS.ORGANIZATION_READ,

    PERMISSIONS.PROJECT_READ,

    PERMISSIONS.WORKFLOW_READ,

    PERMISSIONS.DEPLOYMENT_READ,

    PERMISSIONS.AUDIT_READ,

    PERMISSIONS.TELEMETRY_READ,
  ],

  AGENT: [
    PERMISSIONS.WORKFLOW_EXECUTE,

    PERMISSIONS.AGENT_EXECUTE,
  ],
};

/* =========================================================
 * Permission Checks
 * ========================================================= */

export const getPermissionsForRole =
  (
    role: Role
  ): Permission[] => {
    return (
      ROLE_PERMISSIONS[
        role
      ] ?? []
    );
  };

export const getPermissionsForRoles =
  (
    roles: Role[]
  ): Permission[] => {
    return Array.from(
      new Set(
        roles.flatMap(
          (
            role
          ) =>
            getPermissionsForRole(
              role
            )
        )
      )
    );
  };

export const hasPermission =
  (
    payload: Pick<
      AuthJwtPayload,
      | "roles"
      | "permissions"
      | "userId"
    >,
    permission: Permission
  ): boolean => {
    const directPermissions =
      payload.permissions ??
      [];

    if (
      directPermissions.includes(
        permission
      )
    ) {
      return true;
    }

    const roles =
      (payload.roles ??
        []) as Role[];

    const rolePermissions =
      getPermissionsForRoles(
        roles
      );

    return rolePermissions.includes(
      permission
    );
  };

export const hasAnyPermission =
  (
    payload: Pick<
      AuthJwtPayload,
      | "roles"
      | "permissions"
    >,
    permissions: Permission[]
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

export const hasAllPermissions =
  (
    payload: Pick<
      AuthJwtPayload,
      | "roles"
      | "permissions"
    >,
    permissions: Permission[]
  ): boolean => {
    return permissions.every(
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
 * Role Checks
 * ========================================================= */

export const hasRole = (
  payload: Pick<
    AuthJwtPayload,
    "roles"
  >,
  role: Role
): boolean => {
  return (
    payload.roles?.includes(
      role
    ) ?? false
  );
};

export const hasAnyRole = (
  payload: Pick<
    AuthJwtPayload,
    "roles"
  >,
  roles: Role[]
): boolean => {
  return roles.some(
    (role) =>
      hasRole(
        payload,
        role
      )
  );
};

export const isAdmin = (
  payload: Pick<
    AuthJwtPayload,
    "roles"
  >
): boolean => {
  return hasAnyRole(
    payload,
    [
      ROLES.SUPER_ADMIN,
      ROLES.ADMIN,
    ]
  );
};

/* =========================================================
 * Authorization Enforcement
 * ========================================================= */

export class AuthorizationError extends Error {
  constructor(
    message = "Unauthorized"
  ) {
    super(message);

    this.name =
      "AuthorizationError";
  }
}

export const requirePermission =
  (
    payload: Pick<
      AuthJwtPayload,
      | "roles"
      | "permissions"
      | "userId"
    >,
    permission: Permission
  ): void => {
    const allowed =
      hasPermission(
        payload,
        permission
      );

    if (!allowed) {
      trackSecurityEvent(
        "permission_denied",
        "HIGH"
      );

      logger.warn({
        message:
          "Permission denied",

        userId:
          payload.userId,

        permission,
      });

      throw new AuthorizationError(
        `Missing permission: ${permission}`
      );
    }
  };

export const requireRole = (
  payload: Pick<
    AuthJwtPayload,
    | "roles"
    | "userId"
  >,
  role: Role
): void => {
    const allowed =
      hasRole(
        payload,
        role
      );

    if (!allowed) {
      trackSecurityEvent(
        "role_denied",
        "HIGH"
      );

      logger.warn({
        message:
          "Role denied",

        userId:
          payload.userId,

        role,
      });

      throw new AuthorizationError(
        `Missing role: ${role}`
      );
    }
  };

/* =========================================================
 * Resource Ownership
 * ========================================================= */

export const isResourceOwner =
  (
    payload: Pick<
      AuthJwtPayload,
      "userId"
    >,
    ownerId: string
  ): boolean => {
    return (
      payload.userId ===
      ownerId
    );
  };

export const canAccessOrganization =
  (
    payload: Pick<
      AuthJwtPayload,
      | "organizationId"
      | "roles"
    >,
    organizationId: string
  ): boolean => {
    if (
      hasRole(
        payload,
        ROLES.SUPER_ADMIN
      )
    ) {
      return true;
    }

    return (
      payload.organizationId ===
      organizationId
    );
  };

/* =========================================================
 * Permission Utilities
 * ========================================================= */

export const listPermissions =
  (): Permission[] => {
    return Object.values(
      PERMISSIONS
    );
  };

export const listRoles =
  (): Role[] => {
    return Object.values(
      ROLES
    );
  };

export const getRoleHierarchy =
  (): Role[] => {
    return [
      ROLES.SUPER_ADMIN,
      ROLES.ADMIN,
      ROLES.OWNER,
      ROLES.DEVELOPER,
      ROLES.OPERATOR,
      ROLES.AUDITOR,
      ROLES.VIEWER,
      ROLES.AGENT,
    ];
  };

export const compareRoles = (
  roleA: Role,
  roleB: Role
): number => {
  const hierarchy =
    getRoleHierarchy();

  return (
    hierarchy.indexOf(
      roleA
    ) -
    hierarchy.indexOf(
      roleB
    )
  );
};

/* =========================================================
 * Audit Logging
 * ========================================================= */

export const logAuthorizationCheck =
  (
    userId: string,
    permission: Permission,
    granted: boolean
  ): void => {
    logger.info({
      type: "AUTHORIZATION",

      userId,

      permission,

      granted,
    });
  };

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  ROLES,

  PERMISSIONS,

  ROLE_PERMISSIONS,

  hasPermission,

  hasAnyPermission,

  hasAllPermissions,

  hasRole,

  hasAnyRole,

  isAdmin,

  requirePermission,

  requireRole,

  isResourceOwner,

  canAccessOrganization,

  listPermissions,

  listRoles,

  compareRoles,
};