"use client";

import * as React from "react";

import { Slot } from "@radix-ui/react-slot";

import { cva, type VariantProps } from "class-variance-authority";

import { Loader2 } from "lucide-react";

import { cn } from "@/lib/utils";

const buttonVariants = cva(
  [
    "inline-flex",
    "items-center",
    "justify-center",
    "gap-2",
    "whitespace-nowrap",
    "rounded-md",
    "text-sm",
    "font-medium",
    "transition-all",
    "duration-200",
    "ease-operational",
    "focus-visible:outline-none",
    "focus-visible:ring-2",
    "focus-visible:ring-ring",
    "focus-visible:ring-offset-2",
    "focus-visible:ring-offset-background",
    "disabled:pointer-events-none",
    "disabled:opacity-50",
    "select-none"
  ].join(" "),
  {
    variants: {
      variant: {
        default: [
          "bg-primary",
          "text-primary-foreground",
          "hover:bg-primary/90",
          "shadow-md"
        ].join(" "),

        secondary: [
          "bg-secondary",
          "text-secondary-foreground",
          "hover:bg-secondary/80"
        ].join(" "),

        outline: [
          "border",
          "border-border",
          "bg-transparent",
          "hover:bg-muted",
          "hover:text-foreground"
        ].join(" "),

        ghost: [
          "bg-transparent",
          "hover:bg-muted",
          "hover:text-foreground"
        ].join(" "),

        destructive: [
          "bg-destructive",
          "text-destructive-foreground",
          "hover:bg-destructive/90"
        ].join(" "),

        success: [
          "bg-audit-success",
          "text-white",
          "hover:opacity-90"
        ].join(" "),

        terminal: [
          "bg-terminal",
          "text-terminal-foreground",
          "border",
          "border-border",
          "hover:brightness-110",
          "font-mono"
        ].join(" ")
      },

      size: {
        sm: [
          "h-8",
          "px-3",
          "text-xs"
        ].join(" "),

        md: [
          "h-10",
          "px-4",
          "py-2"
        ].join(" "),

        lg: [
          "h-12",
          "px-6",
          "text-base"
        ].join(" "),

        icon: [
          "h-10",
          "w-10",
          "p-0"
        ].join(" ")
      },

      fullWidth: {
        true: "w-full",

        false: ""
      }
    },

    defaultVariants: {
      variant: "default",

      size: "md",

      fullWidth: false
    }
  }
);

export interface ButtonProperties
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {
  readonly asChild?: boolean;

  readonly loading?: boolean;

  readonly leftIcon?: React.ReactNode;

  readonly rightIcon?: React.ReactNode;
}

const Button = React.forwardRef<
  HTMLButtonElement,
  ButtonProperties
>(
  (
    {
      className,
      variant,
      size,
      fullWidth,
      asChild = false,
      loading = false,
      leftIcon,
      rightIcon,
      children,
      disabled,
      ...properties
    },
    reference
  ) => {
    const Component = asChild ? Slot : "button";

    const isDisabled = disabled || loading;

    return (
      <Component
        ref={reference}
        className={cn(
          buttonVariants({
            variant,
            size,
            fullWidth
          }),
          className
        )}
        disabled={isDisabled}
        data-loading={loading}
        {...properties}
      >
        {loading ? (
          <Loader2 className="h-4 w-4 animate-spin" />
        ) : (
          leftIcon
        )}

        {children}

        {!loading && rightIcon}
      </Component>
    );
  }
);

Button.displayName = "Button";

export {
  Button,
  buttonVariants
};