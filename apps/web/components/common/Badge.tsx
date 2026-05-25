"use client";

import * as React from "react";

import { cva, type VariantProps } from "class-variance-authority";

import { cn } from "@/lib/utils";

const badgeVariants = cva(
  [
    "inline-flex",
    "items-center",
    "rounded-full",
    "border",
    "px-2.5",
    "py-0.5",
    "text-xs",
    "font-semibold",
    "transition-colors",
    "focus:outline-none",
    "focus:ring-2",
    "focus:ring-ring",
    "focus:ring-offset-2",
    "select-none"
  ].join(" "),
  {
    variants: {
      variant: {
        default: [
          "border-transparent",
          "bg-primary",
          "text-primary-foreground"
        ].join(" "),

        secondary: [
          "border-transparent",
          "bg-secondary",
          "text-secondary-foreground"
        ].join(" "),

        outline: [
          "border-border",
          "bg-transparent",
          "text-foreground"
        ].join(" "),

        success: [
          "border-transparent",
          "bg-audit-success/15",
          "text-audit-success"
        ].join(" "),

        warning: [
          "border-transparent",
          "bg-audit-warning/15",
          "text-audit-warning"
        ].join(" "),

        danger: [
          "border-transparent",
          "bg-audit-danger/15",
          "text-audit-danger"
        ].join(" "),

        running: [
          "border-transparent",
          "bg-workflow-running/15",
          "text-workflow-running"
        ].join(" "),

        paused: [
          "border-transparent",
          "bg-workflow-paused/15",
          "text-workflow-paused"
        ].join(" "),

        terminal: [
          "border-border",
          "bg-terminal",
          "text-terminal-foreground",
          "font-mono"
        ].join(" ")
      }
    },

    defaultVariants: {
      variant: "default"
    }
  }
);

export interface BadgeProperties
  extends React.HTMLAttributes<HTMLDivElement>,
    VariantProps<typeof badgeVariants> {}

export function Badge({
  className,
  variant,
  ...properties
}: BadgeProperties): React.ReactElement {
  return (
    <div
      className={cn(
        badgeVariants({
          variant
        }),
        className
      )}
      {...properties}
    />
  );
}

export {
  badgeVariants
};