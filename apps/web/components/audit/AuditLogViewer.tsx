"use client";

import * as React from "react";

import {
  Download,
  FileSearch,
  Filter,
  Loader2,
  RefreshCcw,
  Search,
  ShieldAlert,
  TerminalSquare
} from "lucide-react";

import { cn } from "@/lib/utils";

import { Button } from "@/components/common/Button";

import { Badge } from "@/components/common/Badge";

import {
  AuditEntry,
  type AuditDecision,
  type AuditSeverity
} from "@/components/audit/AuditEntry";

export interface AuditLogRecord {
  readonly id: string;

  readonly title: string;

  readonly description: string;

  readonly timestamp: string;

  readonly actor: string;

  readonly category: string;

  readonly severity: AuditSeverity;

  readonly decision?: AuditDecision;

  readonly evidence?: string[];

  readonly metadata?: Record<
    string,
    string | number | boolean
  >;
}

export interface AuditLogViewerProperties {
  readonly records: AuditLogRecord[];

  readonly loading?: boolean;

  readonly searchable?: boolean;

  readonly filterable?: boolean;

  readonly downloadable?: boolean;

  readonly refreshable?: boolean;

  readonly className?: string;

  readonly onRefresh?: () => void;
}

const SEVERITY_OPTIONS: AuditSeverity[] =
  [
    "INFO",
    "LOW",
    "MEDIUM",
    "HIGH",
    "CRITICAL"
  ];

export function AuditLogViewer({
  records,
  loading = false,
  searchable = true,
  filterable = true,
  downloadable = true,
  refreshable = true,
  className,
  onRefresh
}: AuditLogViewerProperties): React.ReactElement {
  const [search, setSearch] =
    React.useState<string>("");

  const [selectedSeverity, setSelectedSeverity] =
    React.useState<AuditSeverity | "ALL">(
      "ALL"
    );

  const filteredRecords =
    React.useMemo(() => {
      return records.filter((record) => {
        const matchesSearch =
          search.length === 0 ||
          record.title
            .toLowerCase()
            .includes(
              search.toLowerCase()
            ) ||
          record.description
            .toLowerCase()
            .includes(
              search.toLowerCase()
            ) ||
          record.actor
            .toLowerCase()
            .includes(
              search.toLowerCase()
            ) ||
          record.category
            .toLowerCase()
            .includes(
              search.toLowerCase()
            );

        const matchesSeverity =
          selectedSeverity === "ALL"
            ? true
            : record.severity ===
              selectedSeverity;

        return (
          matchesSearch &&
          matchesSeverity
        );
      });
    }, [
      records,
      search,
      selectedSeverity
    ]);

  const handleDownload =
    (): void => {
      const serialized =
        JSON.stringify(
          filteredRecords,
          null,
          2
        );

      const blob = new Blob(
        [serialized],
        {
          type: "application/json"
        }
      );

      const objectUrl =
        URL.createObjectURL(blob);

      const link =
        document.createElement("a");

      link.href = objectUrl;

      link.download =
        "autocto-audit-log.json";

      link.click();

      URL.revokeObjectURL(objectUrl);
    };

  return (
    <div
      className={cn(
        "overflow-hidden rounded-2xl border border-border",
        "bg-card/80 backdrop-blur-sm",
        className
      )}
    >
      <div
        className={cn(
          "border-b border-border px-6 py-5"
        )}
      >
        <div
          className={cn(
            "flex flex-col gap-6"
          )}
        >
          <div
            className={cn(
              "flex flex-col gap-5",
              "xl:flex-row xl:items-start xl:justify-between"
            )}
          >
            <div
              className={cn(
                "flex items-start gap-4"
              )}
            >
              <div
                className={cn(
                  "flex h-14 w-14 items-center justify-center",
                  "rounded-2xl border border-primary/20",
                  "bg-primary/10"
                )}
              >
                <FileSearch
                  className={cn(
                    "h-7 w-7 text-primary"
                  )}
                />
              </div>

              <div
                className={cn(
                  "space-y-3"
                )}
              >
                <div
                  className={cn(
                    "flex flex-wrap items-center gap-2"
                  )}
                >
                  <h2
                    className={cn(
                      "text-2xl font-semibold tracking-tight"
                    )}
                  >
                    Audit Log Viewer
                  </h2>

                  <Badge variant="terminal">
                    Governance Evidence
                  </Badge>

                  <Badge variant="success">
                    Immutable Logging
                  </Badge>
                </div>

                <p
                  className={cn(
                    "max-w-4xl text-sm leading-7 text-muted-foreground"
                  )}
                >
                  Deterministic audit evidence
                  preservation for governance
                  validation, operational review,
                  escalation traceability, release
                  approval workflows, and security
                  compliance analysis.
                </p>
              </div>
            </div>

            <div
              className={cn(
                "flex flex-wrap items-center gap-2"
              )}
            >
              {refreshable ? (
                <Button
                  variant="outline"
                  size="sm"
                  onClick={onRefresh}
                  leftIcon={
                    <RefreshCcw className="h-4 w-4" />
                  }
                >
                  Refresh
                </Button>
              ) : null}

              {downloadable ? (
                <Button
                  size="sm"
                  onClick={handleDownload}
                  leftIcon={
                    <Download className="h-4 w-4" />
                  }
                >
                  Export Logs
                </Button>
              ) : null}
            </div>
          </div>

          <div
            className={cn(
              "grid grid-cols-1 gap-4",
              "lg:grid-cols-4"
            )}
          >
            <div
              className={cn(
                "rounded-xl border border-border",
                "bg-background/50 p-4"
              )}
            >
              <div
                className={cn(
                  "text-xs uppercase tracking-wide text-muted-foreground"
                )}
              >
                Total Records
              </div>

              <div
                className={cn(
                  "mt-2 text-2xl font-semibold"
                )}
              >
                {records.length}
              </div>
            </div>

            <div
              className={cn(
                "rounded-xl border border-border",
                "bg-background/50 p-4"
              )}
            >
              <div
                className={cn(
                  "text-xs uppercase tracking-wide text-muted-foreground"
                )}
              >
                Critical Findings
              </div>

              <div
                className={cn(
                  "mt-2 text-2xl font-semibold text-audit-danger"
                )}
              >
                {
                  records.filter(
                    (
                      record
                    ) =>
                      record.severity ===
                      "CRITICAL"
                  ).length
                }
              </div>
            </div>

            <div
              className={cn(
                "rounded-xl border border-border",
                "bg-background/50 p-4"
              )}
            >
              <div
                className={cn(
                  "text-xs uppercase tracking-wide text-muted-foreground"
                )}
              >
                Escalations
              </div>

              <div
                className={cn(
                  "mt-2 text-2xl font-semibold text-audit-warning"
                )}
              >
                {
                  records.filter(
                    (
                      record
                    ) =>
                      record.decision ===
                      "ESCALATED"
                  ).length
                }
              </div>
            </div>

            <div
              className={cn(
                "rounded-xl border border-border",
                "bg-background/50 p-4"
              )}
            >
              <div
                className={cn(
                  "text-xs uppercase tracking-wide text-muted-foreground"
                )}
              >
                Approved Reviews
              </div>

              <div
                className={cn(
                  "mt-2 text-2xl font-semibold text-audit-success"
                )}
              >
                {
                  records.filter(
                    (
                      record
                    ) =>
                      record.decision ===
                      "APPROVED"
                  ).length
                }
              </div>
            </div>
          </div>

          {(searchable ||
            filterable) && (
            <div
              className={cn(
                "flex flex-col gap-4",
                "xl:flex-row xl:items-center xl:justify-between"
              )}
            >
              {searchable ? (
                <div
                  className={cn(
                    "relative w-full xl:max-w-xl"
                  )}
                >
                  <Search
                    className={cn(
                      "absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground"
                    )}
                  />

                  <input
                    type="text"
                    value={search}
                    onChange={(
                      event
                    ) => {
                      setSearch(
                        event.target
                          .value
                      );
                    }}
                    placeholder="Search audit evidence, governance events, findings..."
                    className={cn(
                      "h-12 w-full rounded-xl border border-border",
                      "bg-background/60 pl-11 pr-4",
                      "text-sm outline-none transition-colors",
                      "placeholder:text-muted-foreground",
                      "focus:border-primary focus:ring-2 focus:ring-primary/20"
                    )}
                  />
                </div>
              ) : null}

              {filterable ? (
                <div
                  className={cn(
                    "flex flex-wrap items-center gap-2"
                  )}
                >
                  <div
                    className={cn(
                      "flex items-center gap-2 text-sm text-muted-foreground"
                    )}
                  >
                    <Filter className="h-4 w-4" />

                    Severity
                  </div>

                  <button
                    type="button"
                    onClick={() => {
                      setSelectedSeverity(
                        "ALL"
                      );
                    }}
                    className={cn(
                      "rounded-lg border px-3 py-2 text-sm transition-all",
                      selectedSeverity ===
                        "ALL"
                        ? "border-primary bg-primary text-primary-foreground"
                        : "border-border bg-background/50 hover:border-primary/40"
                    )}
                  >
                    ALL
                  </button>

                  {SEVERITY_OPTIONS.map(
                    (severity) => {
                      return (
                        <button
                          key={severity}
                          type="button"
                          onClick={() => {
                            setSelectedSeverity(
                              severity
                            );
                          }}
                          className={cn(
                            "rounded-lg border px-3 py-2 text-sm transition-all",
                            selectedSeverity ===
                              severity
                              ? "border-primary bg-primary text-primary-foreground"
                              : "border-border bg-background/50 hover:border-primary/40"
                          )}
                        >
                          {severity}
                        </button>
                      );
                    }
                  )}
                </div>
              ) : null}
            </div>
          )}
        </div>
      </div>

      <div
        className={cn(
          "max-h-[1200px] overflow-y-auto"
        )}
      >
        {loading ? (
          <div
            className={cn(
              "flex items-center justify-center py-20"
            )}
          >
            <Loader2
              className={cn(
                "h-8 w-8 animate-spin text-primary"
              )}
            />
          </div>
        ) : filteredRecords.length ===
          0 ? (
          <div
            className={cn(
              "flex flex-col items-center justify-center gap-5",
              "px-6 py-24 text-center"
            )}
          >
            <div
              className={cn(
                "flex h-20 w-20 items-center justify-center",
                "rounded-2xl border border-border",
                "bg-background/40"
              )}
            >
              <TerminalSquare
                className={cn(
                  "h-10 w-10 text-muted-foreground"
                )}
              />
            </div>

            <div
              className={cn(
                "space-y-2"
              )}
            >
              <h3
                className={cn(
                  "text-lg font-medium"
                )}
              >
                No audit records found
              </h3>

              <p
                className={cn(
                  "max-w-lg text-sm leading-7 text-muted-foreground"
                )}
              >
                No governance evidence,
                compliance findings, or
                operational review events match
                the active filters or current
                search query.
              </p>
            </div>
          </div>
        ) : (
          <div
            className={cn(
              "space-y-5 p-6"
            )}
          >
            {filteredRecords.map(
              (record) => {
                return (
                  <AuditEntry
                    key={record.id}
                    id={record.id}
                    title={record.title}
                    description={
                      record.description
                    }
                    timestamp={
                      record.timestamp
                    }
                    actor={record.actor}
                    category={
                      record.category
                    }
                    severity={
                      record.severity
                    }
                    decision={
                      record.decision
                    }
                    evidence={
                      record.evidence
                    }
                    metadata={
                      record.metadata
                    }
                  />
                );
              }
            )}
          </div>
        )}
      </div>

      <div
        className={cn(
          "border-t border-border",
          "bg-background/20 px-6 py-4"
        )}
      >
        <div
          className={cn(
            "flex flex-col gap-3",
            "lg:flex-row lg:items-center lg:justify-between"
          )}
        >
          <div
            className={cn(
              "flex flex-wrap items-center gap-2"
            )}
          >
            <Badge variant="success">
              Audit Preservation Enabled
            </Badge>

            <Badge variant="outline">
              Immutable Evidence Chain
            </Badge>

            <Badge variant="terminal">
              Governance Traceability
            </Badge>
          </div>

          <div
            className={cn(
              "flex items-center gap-2 text-xs text-muted-foreground"
            )}
          >
            <ShieldAlert className="h-4 w-4" />

            <span>
              Structured audit evidence retained
              for replay, compliance validation,
              and escalation review workflows.
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}

export default AuditLogViewer;