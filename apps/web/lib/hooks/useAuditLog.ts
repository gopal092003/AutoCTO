"use client";

import * as React from "react";

import {
  useTypedWebSocket
} from "@/lib/hooks/useWebSocket";

import {
  WebSocketMessageType
} from "@/lib/ws";

export type AuditSeverity =
  | "INFO"
  | "LOW"
  | "MEDIUM"
  | "HIGH"
  | "CRITICAL";

export type AuditDecision =
  | "APPROVED"
  | "REJECTED"
  | "CHANGES_REQUIRED"
  | "ESCALATED"
  | "PENDING";

export type AuditCategory =
  | "SECURITY"
  | "GOVERNANCE"
  | "DEPLOYMENT"
  | "WORKFLOW"
  | "COMPLIANCE"
  | "INFRASTRUCTURE"
  | "AGENT"
  | "SYSTEM";

export interface AuditEvidence {
  readonly id: string;

  readonly type:
    | "LOG"
    | "REPORT"
    | "TRACE"
    | "ARTIFACT"
    | "SNAPSHOT"
    | "SCREENSHOT";

  readonly label: string;

  readonly createdAt: string;

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;
}

export interface AuditLogEntry {
  readonly id: string;

  readonly timestamp: string;

  readonly title: string;

  readonly description: string;

  readonly severity: AuditSeverity;

  readonly category: AuditCategory;

  readonly decision?: AuditDecision;

  readonly actor: string;

  readonly deterministic: boolean;

  readonly governanceValidated: boolean;

  readonly escalationRequired: boolean;

  readonly workflowId?: string;

  readonly deploymentId?: string;

  readonly projectId?: string;

  readonly evidence: readonly AuditEvidence[];

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;
}

export interface AuditLogEventPayload {
  readonly type:
    | "AUDIT_CREATED"
    | "AUDIT_UPDATED"
    | "AUDIT_ESCALATED"
    | "AUDIT_APPROVED"
    | "AUDIT_REJECTED";

  readonly payload: AuditLogEntry;

  readonly timestamp: string;
}

export interface AuditLogFilters {
  readonly severity?: readonly AuditSeverity[];

  readonly category?: readonly AuditCategory[];

  readonly decision?: readonly AuditDecision[];

  readonly workflowId?: string;

  readonly deploymentId?: string;

  readonly search?: string;
}

export interface AuditLogMetrics {
  readonly totalEntries: number;

  readonly criticalEntries: number;

  readonly escalatedEntries: number;

  readonly approvedEntries: number;

  readonly rejectedEntries: number;
}

export interface UseAuditLogResult {
  readonly entries: readonly AuditLogEntry[];

  readonly filteredEntries: readonly AuditLogEntry[];

  readonly loading: boolean;

  readonly connected: boolean;

  readonly deterministic: boolean;

  readonly governanceValidated: boolean;

  readonly metrics: AuditLogMetrics;

  readonly filters: AuditLogFilters;

  readonly setFilters: (
    filters: AuditLogFilters
  ) => void;

  readonly clearFilters: () => void;

  readonly addEntry: (
    entry: AuditLogEntry
  ) => void;

  readonly updateEntry: (
    entryId: string,

    updates: Partial<AuditLogEntry>
  ) => void;

  readonly clearEntries: () => void;

  readonly getEntry: (
    entryId: string
  ) => AuditLogEntry | undefined;
}

function matchesFilters(
  entry: AuditLogEntry,

  filters: AuditLogFilters
): boolean {
  if (
    filters.severity &&
    filters.severity.length > 0 &&
    !filters.severity.includes(
      entry.severity
    )
  ) {
    return false;
  }

  if (
    filters.category &&
    filters.category.length > 0 &&
    !filters.category.includes(
      entry.category
    )
  ) {
    return false;
  }

  if (
    filters.decision &&
    filters.decision.length > 0 &&
    (
      !entry.decision ||
      !filters.decision.includes(
        entry.decision
      )
    )
  ) {
    return false;
  }

  if (
    filters.workflowId &&
    entry.workflowId !==
      filters.workflowId
  ) {
    return false;
  }

  if (
    filters.deploymentId &&
    entry.deploymentId !==
      filters.deploymentId
  ) {
    return false;
  }

  if (
    filters.search &&
    filters.search.trim()
      .length > 0
  ) {
    const normalizedSearch =
      filters.search.toLowerCase();

    const searchableContent =
      [
        entry.title,

        entry.description,

        entry.actor,

        entry.category,

        entry.severity,

        entry.decision
      ]
        .filter(Boolean)
        .join(" ")
        .toLowerCase();

    if (
      !searchableContent.includes(
        normalizedSearch
      )
    ) {
      return false;
    }
  }

  return true;
}

function calculateMetrics(
  entries: readonly AuditLogEntry[]
): AuditLogMetrics {
  return {
    totalEntries:
      entries.length,

    criticalEntries:
      entries.filter(
        (entry) =>
          entry.severity ===
          "CRITICAL"
      ).length,

    escalatedEntries:
      entries.filter(
        (entry) =>
          entry.decision ===
            "ESCALATED" ||
          entry.escalationRequired
      ).length,

    approvedEntries:
      entries.filter(
        (entry) =>
          entry.decision ===
          "APPROVED"
      ).length,

    rejectedEntries:
      entries.filter(
        (entry) =>
          entry.decision ===
          "REJECTED"
      ).length
  };
}

export function useAuditLog():
  UseAuditLogResult {
  const [entries, setEntries] =
    React.useState<
      readonly AuditLogEntry[]
    >([]);

  const [filters, setFilters] =
    React.useState<
      AuditLogFilters
    >({});

  const [loading, setLoading] =
    React.useState<boolean>(
      true
    );

  const webSocket =
    useTypedWebSocket<AuditLogEventPayload>(
      {
        autoConnect: true,

        filterTypes: [
          WebSocketMessageType.AUDIT_EVENT
        ],

        onMessage: (
          message
        ) => {
          const payload =
            message.payload;

          if (
            !payload?.payload
          ) {
            return;
          }

          setEntries(
            (
              previousEntries
            ) => {
              const existingEntry =
                previousEntries.find(
                  (
                    entry
                  ) =>
                    entry.id ===
                    payload.payload.id
                );

              if (
                existingEntry
              ) {
                return previousEntries.map(
                  (
                    entry
                  ) => {
                    if (
                      entry.id !==
                      payload.payload.id
                    ) {
                      return entry;
                    }

                    return {
                      ...entry,

                      ...payload.payload
                    };
                  }
                );
              }

              return [
                payload.payload,

                ...previousEntries
              ].sort(
                (
                  left,
                  right
                ) => {
                  return new Date(
                    right.timestamp
                  ).getTime() -
                    new Date(
                      left.timestamp
                    ).getTime();
                }
              );
            }
          );

          setLoading(false);
        }
      }
    );

  const filteredEntries =
    React.useMemo(() => {
      return entries.filter(
        (entry) => {
          return matchesFilters(
            entry,
            filters
          );
        }
      );
    }, [
      entries,
      filters
    ]);

  const metrics =
    React.useMemo(() => {
      return calculateMetrics(
        filteredEntries
      );
    }, [filteredEntries]);

  const clearFilters =
    React.useCallback(
      (): void => {
        setFilters({});
      },
      []
    );

  const addEntry =
    React.useCallback(
      (
        entry: AuditLogEntry
      ): void => {
        setEntries(
          (
            previousEntries
          ) => {
            return [
              entry,

              ...previousEntries
            ].sort(
              (
                left,
                right
              ) => {
                return new Date(
                  right.timestamp
                ).getTime() -
                  new Date(
                    left.timestamp
                  ).getTime();
              }
            );
          }
        );
      },
      []
    );

  const updateEntry =
    React.useCallback(
      (
        entryId: string,

        updates: Partial<AuditLogEntry>
      ): void => {
        setEntries(
          (
            previousEntries
          ) => {
            return previousEntries.map(
              (
                entry
              ) => {
                if (
                  entry.id !==
                  entryId
                ) {
                  return entry;
                }

                return {
                  ...entry,

                  ...updates
                };
              }
            );
          }
        );
      },
      []
    );

  const clearEntries =
    React.useCallback(
      (): void => {
        setEntries([]);

        setLoading(false);
      },
      []
    );

  const getEntry =
    React.useCallback(
      (
        entryId: string
      ):
        | AuditLogEntry
        | undefined => {
        return entries.find(
          (
            entry
          ) =>
            entry.id ===
            entryId
        );
      },
      [entries]
    );

  React.useEffect(() => {
    if (
      webSocket.connected
    ) {
      setLoading(false);
    }
  }, [
    webSocket.connected
  ]);

  return {
    entries,

    filteredEntries,

    loading,

    connected:
      webSocket.connected,

    deterministic:
      webSocket.deterministic,

    governanceValidated:
      webSocket.governanceValidated,

    metrics,

    filters,

    setFilters,

    clearFilters,

    addEntry,

    updateEntry,

    clearEntries,

    getEntry
  };
}