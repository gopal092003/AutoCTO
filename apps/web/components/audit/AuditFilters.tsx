"use client";

import * as React from "react";

import {
  CalendarDays,
  Filter,
  RotateCcw,
  Search,
  ShieldAlert
} from "lucide-react";

import { cn } from "@/lib/utils";

import { Button } from "@/components/common/Button";

import { Badge } from "@/components/common/Badge";

import type {
  AuditDecision,
  AuditSeverity
} from "@/components/audit/AuditEntry";

export interface AuditFiltersValue {
  readonly search: string;

  readonly severities: AuditSeverity[];

  readonly decisions: AuditDecision[];

  readonly categories: string[];

  readonly dateRange?: string;
}

export interface AuditFiltersProperties {
  readonly value: AuditFiltersValue;

  readonly availableCategories?: string[];

  readonly className?: string;

  readonly onChange: (
    value: AuditFiltersValue
  ) => void;

  readonly onReset?: () => void;
}

const AUDIT_SEVERITIES: AuditSeverity[] =
  [
    "INFO",
    "LOW",
    "MEDIUM",
    "HIGH",
    "CRITICAL"
  ];

const AUDIT_DECISIONS: AuditDecision[] =
  [
    "APPROVED",
    "REJECTED",
    "CHANGES_REQUIRED",
    "ESCALATED",
    "PENDING"
  ];

const DATE_RANGE_OPTIONS = [
  "Last 24 Hours",
  "Last 7 Days",
  "Last 30 Days",
  "Last 90 Days",
  "Custom"
];

function toggleArrayValue<T>(
  values: readonly T[],
  value: T
): T[] {
  if (values.includes(value)) {
    return values.filter(
      (item) => item !== value
    );
  }

  return [...values, value];
}

export function AuditFilters({
  value,
  availableCategories = [],
  className,
  onChange,
  onReset
}: AuditFiltersProperties): React.ReactElement {
  const totalActiveFilters =
    value.severities.length +
    value.decisions.length +
    value.categories.length +
    (value.dateRange ? 1 : 0);

  return (
    <div
      className={cn(
        "rounded-2xl border border-border",
        "bg-card/80 p-6 backdrop-blur-sm",
        className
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
                "flex h-12 w-12 items-center justify-center",
                "rounded-2xl border border-primary/20",
                "bg-primary/10"
              )}
            >
              <Filter
                className={cn(
                  "h-6 w-6 text-primary"
                )}
              />
            </div>

            <div
              className={cn(
                "space-y-2"
              )}
            >
              <div
                className={cn(
                  "flex flex-wrap items-center gap-2"
                )}
              >
                <h2
                  className={cn(
                    "text-xl font-semibold tracking-tight"
                  )}
                >
                  Audit Filters
                </h2>

                <Badge variant="terminal">
                  Governance Search
                </Badge>

                {totalActiveFilters >
                0 ? (
                  <Badge variant="success">
                    {
                      totalActiveFilters
                    }{" "}
                    active
                  </Badge>
                ) : null}
              </div>

              <p
                className={cn(
                  "text-sm leading-7 text-muted-foreground"
                )}
              >
                Filter governance evidence,
                operational escalations,
                compliance findings, and
                deterministic execution audit
                records.
              </p>
            </div>
          </div>

          <div
            className={cn(
              "flex items-center gap-2"
            )}
          >
            <Button
              variant="outline"
              size="sm"
              onClick={onReset}
              leftIcon={
                <RotateCcw className="h-4 w-4" />
              }
            >
              Reset Filters
            </Button>
          </div>
        </div>

        <div
          className={cn(
            "space-y-5"
          )}
        >
          <div
            className={cn(
              "space-y-3"
            )}
          >
            <label
              className={cn(
                "text-sm font-semibold"
              )}
            >
              Search Audit Records
            </label>

            <div
              className={cn(
                "relative"
              )}
            >
              <Search
                className={cn(
                  "absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground"
                )}
              />

              <input
                type="text"
                value={value.search}
                placeholder="Search findings, evidence, governance events..."
                onChange={(event) => {
                  onChange({
                    ...value,

                    search:
                      event.target.value
                  });
                }}
                className={cn(
                  "h-12 w-full rounded-xl border border-border",
                  "bg-background/60 pl-11 pr-4",
                  "text-sm outline-none transition-colors",
                  "placeholder:text-muted-foreground",
                  "focus:border-primary focus:ring-2 focus:ring-primary/20"
                )}
              />
            </div>
          </div>

          <div
            className={cn(
              "grid grid-cols-1 gap-6 xl:grid-cols-3"
            )}
          >
            <div
              className={cn(
                "space-y-4"
              )}
            >
              <div
                className={cn(
                  "flex items-center gap-2"
                )}
              >
                <ShieldAlert
                  className={cn(
                    "h-4 w-4 text-primary"
                  )}
                />

                <h3
                  className={cn(
                    "text-sm font-semibold uppercase tracking-wide text-muted-foreground"
                  )}
                >
                  Severity
                </h3>
              </div>

              <div
                className={cn(
                  "flex flex-wrap gap-2"
                )}
              >
                {AUDIT_SEVERITIES.map(
                  (severity) => {
                    const active =
                      value.severities.includes(
                        severity
                      );

                    return (
                      <button
                        key={severity}
                        type="button"
                        onClick={() => {
                          onChange({
                            ...value,

                            severities:
                              toggleArrayValue(
                                value.severities,
                                severity
                              )
                          });
                        }}
                        className={cn(
                          "rounded-lg border px-3 py-2 text-sm transition-all",
                          active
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
            </div>

            <div
              className={cn(
                "space-y-4"
              )}
            >
              <div
                className={cn(
                  "flex items-center gap-2"
                )}
              >
                <Filter
                  className={cn(
                    "h-4 w-4 text-primary"
                  )}
                />

                <h3
                  className={cn(
                    "text-sm font-semibold uppercase tracking-wide text-muted-foreground"
                  )}
                >
                  Decisions
                </h3>
              </div>

              <div
                className={cn(
                  "flex flex-wrap gap-2"
                )}
              >
                {AUDIT_DECISIONS.map(
                  (decision) => {
                    const active =
                      value.decisions.includes(
                        decision
                      );

                    return (
                      <button
                        key={decision}
                        type="button"
                        onClick={() => {
                          onChange({
                            ...value,

                            decisions:
                              toggleArrayValue(
                                value.decisions,
                                decision
                              )
                          });
                        }}
                        className={cn(
                          "rounded-lg border px-3 py-2 text-sm transition-all",
                          active
                            ? "border-primary bg-primary text-primary-foreground"
                            : "border-border bg-background/50 hover:border-primary/40"
                        )}
                      >
                        {decision}
                      </button>
                    );
                  }
                )}
              </div>
            </div>

            <div
              className={cn(
                "space-y-4"
              )}
            >
              <div
                className={cn(
                  "flex items-center gap-2"
                )}
              >
                <CalendarDays
                  className={cn(
                    "h-4 w-4 text-primary"
                  )}
                />

                <h3
                  className={cn(
                    "text-sm font-semibold uppercase tracking-wide text-muted-foreground"
                  )}
                >
                  Date Range
                </h3>
              </div>

              <div
                className={cn(
                  "flex flex-wrap gap-2"
                )}
              >
                {DATE_RANGE_OPTIONS.map(
                  (range) => {
                    const active =
                      value.dateRange ===
                      range;

                    return (
                      <button
                        key={range}
                        type="button"
                        onClick={() => {
                          onChange({
                            ...value,

                            dateRange:
                              active
                                ? undefined
                                : range
                          });
                        }}
                        className={cn(
                          "rounded-lg border px-3 py-2 text-sm transition-all",
                          active
                            ? "border-primary bg-primary text-primary-foreground"
                            : "border-border bg-background/50 hover:border-primary/40"
                        )}
                      >
                        {range}
                      </button>
                    );
                  }
                )}
              </div>
            </div>
          </div>

          {availableCategories.length >
          0 ? (
            <div
              className={cn(
                "space-y-4"
              )}
            >
              <h3
                className={cn(
                  "text-sm font-semibold uppercase tracking-wide text-muted-foreground"
                )}
              >
                Categories
              </h3>

              <div
                className={cn(
                  "flex flex-wrap gap-2"
                )}
              >
                {availableCategories.map(
                  (category) => {
                    const active =
                      value.categories.includes(
                        category
                      );

                    return (
                      <button
                        key={category}
                        type="button"
                        onClick={() => {
                          onChange({
                            ...value,

                            categories:
                              toggleArrayValue(
                                value.categories,
                                category
                              )
                          });
                        }}
                        className={cn(
                          "rounded-lg border px-3 py-2 text-sm transition-all",
                          active
                            ? "border-primary bg-primary text-primary-foreground"
                            : "border-border bg-background/50 hover:border-primary/40"
                        )}
                      >
                        {category}
                      </button>
                    );
                  }
                )}
              </div>
            </div>
          ) : null}
        </div>
      </div>
    </div>
  );
}