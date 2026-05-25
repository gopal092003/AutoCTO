"use client";

import * as React from "react";

import {
  ArrowRight,
  FileSearch,
  FolderOpen,
  Rocket,
  ShieldAlert,
  Workflow
} from "lucide-react";

import { cn } from "@/lib/utils";

import { Button } from "@/components/common/Button";

export interface EmptyStateProperties {
  readonly title: string;

  readonly description: string;

  readonly icon?:
    | "projects"
    | "workflow"
    | "audit"
    | "deploy"
    | "search"
    | React.ReactNode;

  readonly actionLabel?: string;

  readonly onAction?: () => void;

  readonly secondaryActionLabel?: string;

  readonly onSecondaryAction?: () => void;

  readonly className?: string;

  readonly compact?: boolean;
}

function resolveIcon(
  icon: EmptyStateProperties["icon"]
): React.ReactNode {
  if (React.isValidElement(icon)) {
    return icon;
  }

  switch (icon) {
    case "projects":
      return (
        <FolderOpen className="h-10 w-10" />
      );

    case "workflow":
      return (
        <Workflow className="h-10 w-10" />
      );

    case "audit":
      return (
        <ShieldAlert className="h-10 w-10" />
      );

    case "deploy":
      return (
        <Rocket className="h-10 w-10" />
      );

    case "search":
    default:
      return (
        <FileSearch className="h-10 w-10" />
      );
  }
}

export function EmptyState({
  title,
  description,
  icon = "search",
  actionLabel,
  onAction,
  secondaryActionLabel,
  onSecondaryAction,
  className,
  compact = false
}: EmptyStateProperties): React.ReactElement {
  return (
    <div
      className={cn(
        "flex w-full flex-col items-center justify-center",
        "rounded-2xl border border-dashed border-border",
        "bg-card/40 text-center",
        compact
          ? "px-6 py-10"
          : "px-8 py-16",
        className
      )}
    >
      <div
        className={cn(
          "mb-6 flex items-center justify-center",
          "rounded-2xl border border-border",
          "bg-background/70",
          compact
            ? "h-16 w-16"
            : "h-20 w-20"
        )}
      >
        <div
          className={cn(
            "text-primary"
          )}
        >
          {resolveIcon(icon)}
        </div>
      </div>

      <div
        className={cn(
          "max-w-xl space-y-3"
        )}
      >
        <h3
          className={cn(
            compact
              ? "text-xl"
              : "text-2xl",
            "font-semibold tracking-tight"
          )}
        >
          {title}
        </h3>

        <p
          className={cn(
            "text-sm leading-7 text-muted-foreground",
            compact
              ? "max-w-md"
              : "max-w-lg"
          )}
        >
          {description}
        </p>
      </div>

      {(actionLabel ||
        secondaryActionLabel) && (
        <div
          className={cn(
            "mt-8 flex flex-col gap-3",
            "sm:flex-row sm:items-center"
          )}
        >
          {actionLabel ? (
            <Button
              onClick={onAction}
              rightIcon={
                <ArrowRight className="h-4 w-4" />
              }
            >
              {actionLabel}
            </Button>
          ) : null}

          {secondaryActionLabel ? (
            <Button
              variant="outline"
              onClick={
                onSecondaryAction
              }
            >
              {secondaryActionLabel}
            </Button>
          ) : null}
        </div>
      )}
    </div>
  );
}

export default EmptyState;