"use client";

import * as React from "react";

import { Loader2 } from "lucide-react";

import { cn } from "@/lib/utils";

export interface SpinnerProperties {
  readonly className?: string;

  readonly size?: "xs" | "sm" | "md" | "lg" | "xl";

  readonly label?: string;

  readonly fullScreen?: boolean;

  readonly centered?: boolean;
}

const spinnerSizeMap: Record<
  NonNullable<SpinnerProperties["size"]>,
  string
> = {
  xs: "h-3 w-3",

  sm: "h-4 w-4",

  md: "h-6 w-6",

  lg: "h-8 w-8",

  xl: "h-12 w-12"
};

export function Spinner({
  className,
  size = "md",
  label,
  fullScreen = false,
  centered = true
}: SpinnerProperties): React.ReactElement {
  const spinner = (
    <div
      className={cn(
        "flex items-center gap-3",
        centered && "justify-center",
        className
      )}
      role="status"
      aria-live="polite"
      aria-busy="true"
    >
      <Loader2
        className={cn(
          "animate-spin text-primary",
          spinnerSizeMap[size]
        )}
      />

      {label ? (
        <span className="text-sm text-muted-foreground">
          {label}
        </span>
      ) : null}
    </div>
  );

  if (fullScreen) {
    return (
      <div
        className={cn(
          "fixed inset-0 z-50",
          "flex items-center justify-center",
          "bg-background/80 backdrop-blur-sm"
        )}
      >
        {spinner}
      </div>
    );
  }

  return spinner;
}

export default Spinner;