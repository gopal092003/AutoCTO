/* =========================================================
 * AutoCTO Role Constants
 * ========================================================= */

export const SYSTEM_ROLES = {
  SUPER_ADMIN: "SUPER_ADMIN",
  PLATFORM_ADMIN: "PLATFORM_ADMIN",
  ORGANIZATION_OWNER: "ORGANIZATION_OWNER",
  ORGANIZATION_ADMIN: "ORGANIZATION_ADMIN",
  PROJECT_ADMIN: "PROJECT_ADMIN",
  DEVELOPER: "DEVELOPER",
  VIEWER: "VIEWER",
  BILLING_MANAGER: "BILLING_MANAGER",
  SECURITY_AUDITOR: "SECURITY_AUDITOR",
} as const;

export type SystemRole =
  (typeof SYSTEM_ROLES)[keyof typeof SYSTEM_ROLES];

/* =========================================================
 * Agent Roles
 * ========================================================= */

export const AGENT_ROLES = {
  CEO: "CEO",
  CTO: "CTO",
  ENGINEER: "ENGINEER",
  SECURITY: "SECURITY",
  DEVOPS: "DEVOPS",
  REVIEWER: "REVIEWER",
  SYSTEM: "SYSTEM",
} as const;

export type AgentRole =
  (typeof AGENT_ROLES)[keyof typeof AGENT_ROLES];

/* =========================================================
 * Role Hierarchy
 * ========================================================= */

export const ROLE_HIERARCHY: Record<
  SystemRole,
  number
> = {
  SUPER_ADMIN: 100,

  PLATFORM_ADMIN: 90,

  ORGANIZATION_OWNER: 80,

  ORGANIZATION_ADMIN: 70,

  PROJECT_ADMIN: 60,

  SECURITY_AUDITOR: 55,

  BILLING_MANAGER: 50,

  DEVELOPER: 40,

  VIEWER: 10,
};

/* =========================================================
 * Organization Permissions
 * ========================================================= */

export const ORGANIZATION_PERMISSIONS = {
  ORGANIZATION_READ: "organization:read",
  ORGANIZATION_WRITE: "organization:write",
  ORGANIZATION_DELETE: "organization:delete",

  ORGANIZATION_MEMBERS_INVITE:
    "organization:members:invite",

  ORGANIZATION_MEMBERS_REMOVE:
    "organization:members:remove",

  ORGANIZATION_SETTINGS_UPDATE:
    "organization:settings:update",
} as const;

/* =========================================================
 * Project Permissions
 * ========================================================= */

export const PROJECT_PERMISSIONS = {
  PROJECT_READ: "project:read",

  PROJECT_CREATE: "project:create",

  PROJECT_UPDATE: "project:update",

  PROJECT_DELETE: "project:delete",

  PROJECT_ARCHIVE: "project:archive",

  PROJECT_DEPLOY: "project:deploy",

  PROJECT_ROLLBACK: "project:rollback",
} as const;

/* =========================================================
 * Workflow Permissions
 * ========================================================= */

export const WORKFLOW_PERMISSIONS = {
  WORKFLOW_READ: "workflow:read",

  WORKFLOW_CREATE: "workflow:create",

  WORKFLOW_EXECUTE: "workflow:execute",

  WORKFLOW_CANCEL: "workflow:cancel",

  WORKFLOW_REPLAY: "workflow:replay",

  WORKFLOW_APPROVE: "workflow:approve",
} as const;

/* =========================================================
 * Agent Permissions
 * ========================================================= */

export const AGENT_PERMISSIONS = {
  AGENT_READ: "agent:read",

  AGENT_CREATE: "agent:create",

  AGENT_UPDATE: "agent:update",

  AGENT_DELETE: "agent:delete",

  AGENT_EXECUTE: "agent:execute",

  AGENT_TERMINATE: "agent:terminate",

  AGENT_OVERRIDE_POLICY:
    "agent:override_policy",
} as const;

/* =========================================================
 * Security Permissions
 * ========================================================= */

export const SECURITY_PERMISSIONS = {
  SECURITY_AUDIT_VIEW:
    "security:audit:view",

  SECURITY_SCAN_EXECUTE:
    "security:scan:execute",

  SECURITY_POLICY_UPDATE:
    "security:policy:update",

  SECURITY_SANDBOX_OVERRIDE:
    "security:sandbox:override",

  SECURITY_SECRETS_VIEW:
    "security:secrets:view",
} as const;

/* =========================================================
 * Billing Permissions
 * ========================================================= */

export const BILLING_PERMISSIONS = {
  BILLING_READ: "billing:read",

  BILLING_UPDATE: "billing:update",

  BILLING_INVOICE_VIEW:
    "billing:invoice:view",

  BILLING_USAGE_VIEW:
    "billing:usage:view",

  BILLING_PLAN_CHANGE:
    "billing:plan:change",
} as const;

/* =========================================================
 * Deployment Permissions
 * ========================================================= */

export const DEPLOYMENT_PERMISSIONS = {
  DEPLOYMENT_READ: "deployment:read",

  DEPLOYMENT_EXECUTE:
    "deployment:execute",

  DEPLOYMENT_APPROVE:
    "deployment:approve",

  DEPLOYMENT_ROLLBACK:
    "deployment:rollback",
} as const;

/* =========================================================
 * Audit Permissions
 * ========================================================= */

export const AUDIT_PERMISSIONS = {
  AUDIT_READ: "audit:read",

  AUDIT_EXPORT: "audit:export",

  AUDIT_IMMUTABLE_VIEW:
    "audit:immutable:view",
} as const;

/* =========================================================
 * Complete Permission Registry
 * ========================================================= */

export const PERMISSIONS = {
  ...ORGANIZATION_PERMISSIONS,

  ...PROJECT_PERMISSIONS,

  ...WORKFLOW_PERMISSIONS,

  ...AGENT_PERMISSIONS,

  ...SECURITY_PERMISSIONS,

  ...BILLING_PERMISSIONS,

  ...DEPLOYMENT_PERMISSIONS,

  ...AUDIT_PERMISSIONS,
} as const;

export type Permission =
  (typeof PERMISSIONS)[keyof typeof PERMISSIONS];

/* =========================================================
 * Role Permission Mapping
 * ========================================================= */

export const ROLE_PERMISSIONS: Record<
  SystemRole,
  Permission[]
> = {
  SUPER_ADMIN: Object.values(PERMISSIONS),

  PLATFORM_ADMIN: Object.values(PERMISSIONS),

  ORGANIZATION_OWNER: [
    PERMISSIONS.ORGANIZATION_READ,
    PERMISSIONS.ORGANIZATION_WRITE,
    PERMISSIONS.ORGANIZATION_MEMBERS_INVITE,
    PERMISSIONS.ORGANIZATION_MEMBERS_REMOVE,

    PERMISSIONS.PROJECT_READ,
    PERMISSIONS.PROJECT_CREATE,
    PERMISSIONS.PROJECT_UPDATE,
    PERMISSIONS.PROJECT_DELETE,
    PERMISSIONS.PROJECT_DEPLOY,

    PERMISSIONS.WORKFLOW_READ,
    PERMISSIONS.WORKFLOW_CREATE,
    PERMISSIONS.WORKFLOW_EXECUTE,

    PERMISSIONS.AGENT_READ,
    PERMISSIONS.AGENT_EXECUTE,

    PERMISSIONS.BILLING_READ,
    PERMISSIONS.BILLING_USAGE_VIEW,

    PERMISSIONS.AUDIT_READ,
  ],

  ORGANIZATION_ADMIN: [
    PERMISSIONS.ORGANIZATION_READ,

    PERMISSIONS.PROJECT_READ,
    PERMISSIONS.PROJECT_CREATE,
    PERMISSIONS.PROJECT_UPDATE,

    PERMISSIONS.WORKFLOW_READ,
    PERMISSIONS.WORKFLOW_EXECUTE,

    PERMISSIONS.AGENT_READ,
    PERMISSIONS.AGENT_EXECUTE,

    PERMISSIONS.DEPLOYMENT_EXECUTE,

    PERMISSIONS.AUDIT_READ,
  ],

  PROJECT_ADMIN: [
    PERMISSIONS.PROJECT_READ,
    PERMISSIONS.PROJECT_UPDATE,

    PERMISSIONS.WORKFLOW_READ,
    PERMISSIONS.WORKFLOW_EXECUTE,

    PERMISSIONS.AGENT_READ,
    PERMISSIONS.AGENT_EXECUTE,

    PERMISSIONS.DEPLOYMENT_EXECUTE,
  ],

  SECURITY_AUDITOR: [
    PERMISSIONS.SECURITY_AUDIT_VIEW,
    PERMISSIONS.SECURITY_SCAN_EXECUTE,
    PERMISSIONS.AUDIT_READ,
  ],

  BILLING_MANAGER: [
    PERMISSIONS.BILLING_READ,
    PERMISSIONS.BILLING_UPDATE,
    PERMISSIONS.BILLING_USAGE_VIEW,
    PERMISSIONS.BILLING_INVOICE_VIEW,
  ],

  DEVELOPER: [
    PERMISSIONS.PROJECT_READ,

    PERMISSIONS.WORKFLOW_READ,

    PERMISSIONS.AGENT_READ,
  ],

  VIEWER: [
    PERMISSIONS.PROJECT_READ,
    PERMISSIONS.WORKFLOW_READ,
    PERMISSIONS.AUDIT_READ,
  ],
};

/* =========================================================
 * Default Roles
 * ========================================================= */

export const DEFAULT_ORGANIZATION_ROLE: SystemRole =
  SYSTEM_ROLES.DEVELOPER;

export const DEFAULT_PROJECT_ROLE: SystemRole =
  SYSTEM_ROLES.VIEWER;

/* =========================================================
 * Helper Collections
 * ========================================================= */

export const ADMIN_ROLES: SystemRole[] = [
  SYSTEM_ROLES.SUPER_ADMIN,
  SYSTEM_ROLES.PLATFORM_ADMIN,
  SYSTEM_ROLES.ORGANIZATION_OWNER,
  SYSTEM_ROLES.ORGANIZATION_ADMIN,
];

export const DEPLOYMENT_ROLES: SystemRole[] = [
  SYSTEM_ROLES.SUPER_ADMIN,
  SYSTEM_ROLES.PLATFORM_ADMIN,
  SYSTEM_ROLES.ORGANIZATION_OWNER,
  SYSTEM_ROLES.PROJECT_ADMIN,
];

export const SECURITY_ROLES: SystemRole[] = [
  SYSTEM_ROLES.SUPER_ADMIN,
  SYSTEM_ROLES.SECURITY_AUDITOR,
];

/* =========================================================
 * Utility Helpers
 * ========================================================= */

export const hasPermission = (
  role: SystemRole,
  permission: Permission
): boolean => {
  return ROLE_PERMISSIONS[role]?.includes(
    permission
  );
};

export const isAdminRole = (
  role: SystemRole
): boolean => {
  return ADMIN_ROLES.includes(role);
};

export const canDeploy = (
  role: SystemRole
): boolean => {
  return DEPLOYMENT_ROLES.includes(role);
};