"use client";

import * as React from "react";

import * as ToastPrimitives from "@radix-ui/react-toast";

import { cva, type VariantProps } from "class-variance-authority";

import { X } from "lucide-react";

import { cn } from "@/lib/utils";

const ToastProvider = ToastPrimitives.Provider;

const ToastViewport = React.forwardRef<
  React.ElementRef<typeof ToastPrimitives.Viewport>,
  React.ComponentPropsWithoutRef<typeof ToastPrimitives.Viewport>
>(({ className, ...properties }, reference) => {
  return (
    <ToastPrimitives.Viewport
      ref={reference}
      className={cn(
        "fixed top-0 z-[100]",
        "flex max-h-screen w-full flex-col-reverse p-4",
        "sm:bottom-0 sm:right-0 sm:top-auto",
        "sm:flex-col md:max-w-[420px]",
        className
      )}
      {...properties}
    />
  );
});

ToastViewport.displayName =
  ToastPrimitives.Viewport.displayName;

const toastVariants = cva(
  [
    "group pointer-events-auto relative",
    "flex w-full items-center justify-between",
    "space-x-4 overflow-hidden",
    "rounded-xl border p-5 shadow-2xl",
    "transition-all",
    "data-[swipe=cancel]:translate-x-0",
    "data-[swipe=end]:translate-x-[var(--radix-toast-swipe-end-x)]",
    "data-[swipe=move]:translate-x-[var(--radix-toast-swipe-move-x)]",
    "data-[swipe=move]:transition-none",
    "data-[state=open]:animate-in",
    "data-[state=closed]:animate-out",
    "data-[swipe=end]:animate-out",
    "data-[state=closed]:fade-out-80",
    "data-[state=closed]:slide-out-to-right-full",
    "data-[state=open]:slide-in-from-top-full",
    "sm:data-[state=open]:slide-in-from-bottom-full"
  ].join(" "),
  {
    variants: {
      variant: {
        default: [
          "border-border",
          "bg-card",
          "text-card-foreground"
        ].join(" "),

        success: [
          "border-audit-success/30",
          "bg-audit-success/10",
          "text-foreground"
        ].join(" "),

        warning: [
          "border-audit-warning/30",
          "bg-audit-warning/10",
          "text-foreground"
        ].join(" "),

        danger: [
          "border-audit-danger/30",
          "bg-audit-danger/10",
          "text-foreground"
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

const Toast = React.forwardRef<
  React.ElementRef<typeof ToastPrimitives.Root>,
  React.ComponentPropsWithoutRef<typeof ToastPrimitives.Root> &
    VariantProps<typeof toastVariants>
>(
  (
    {
      className,
      variant,
      ...properties
    },
    reference
  ) => {
    return (
      <ToastPrimitives.Root
        ref={reference}
        className={cn(
          toastVariants({
            variant
          }),
          className
        )}
        {...properties}
      />
    );
  }
);

Toast.displayName =
  ToastPrimitives.Root.displayName;

const ToastAction = React.forwardRef<
  React.ElementRef<typeof ToastPrimitives.Action>,
  React.ComponentPropsWithoutRef<typeof ToastPrimitives.Action>
>(
  (
    {
      className,
      ...properties
    },
    reference
  ) => {
    return (
      <ToastPrimitives.Action
        ref={reference}
        className={cn(
          [
            "inline-flex h-8 shrink-0 items-center justify-center",
            "rounded-md border border-border",
            "bg-transparent px-3 text-sm font-medium",
            "transition-colors",
            "hover:bg-muted",
            "focus:outline-none",
            "focus:ring-2",
            "focus:ring-ring",
            "disabled:pointer-events-none",
            "disabled:opacity-50"
          ].join(" "),
          className
        )}
        {...properties}
      />
    );
  }
);

ToastAction.displayName =
  ToastPrimitives.Action.displayName;

const ToastClose = React.forwardRef<
  React.ElementRef<typeof ToastPrimitives.Close>,
  React.ComponentPropsWithoutRef<typeof ToastPrimitives.Close>
>(
  (
    {
      className,
      ...properties
    },
    reference
  ) => {
    return (
      <ToastPrimitives.Close
        ref={reference}
        toast-close=""
        className={cn(
          [
            "absolute right-2 top-2",
            "rounded-md p-1",
            "text-muted-foreground opacity-0",
            "transition-opacity hover:text-foreground",
            "focus:opacity-100 focus:outline-none",
            "focus:ring-2 focus:ring-ring",
            "group-hover:opacity-100"
          ].join(" "),
          className
        )}
        {...properties}
      >
        <X className="h-4 w-4" />
      </ToastPrimitives.Close>
    );
  }
);

ToastClose.displayName =
  ToastPrimitives.Close.displayName;

const ToastTitle = React.forwardRef<
  React.ElementRef<typeof ToastPrimitives.Title>,
  React.ComponentPropsWithoutRef<typeof ToastPrimitives.Title>
>(
  (
    {
      className,
      ...properties
    },
    reference
  ) => {
    return (
      <ToastPrimitives.Title
        ref={reference}
        className={cn(
          "text-sm font-semibold",
          className
        )}
        {...properties}
      />
    );
  }
);

ToastTitle.displayName =
  ToastPrimitives.Title.displayName;

const ToastDescription = React.forwardRef<
  React.ElementRef<typeof ToastPrimitives.Description>,
  React.ComponentPropsWithoutRef<typeof ToastPrimitives.Description>
>(
  (
    {
      className,
      ...properties
    },
    reference
  ) => {
    return (
      <ToastPrimitives.Description
        ref={reference}
        className={cn(
          "text-sm text-muted-foreground",
          className
        )}
        {...properties}
      />
    );
  }
);

ToastDescription.displayName =
  ToastPrimitives.Description.displayName;

type ToastProperties =
  React.ComponentPropsWithoutRef<typeof Toast>;

type ToastActionElement =
  React.ReactElement<typeof ToastAction>;

export type {
  ToastProperties,
  ToastActionElement
};

export {
  ToastProvider,
  ToastViewport,
  Toast,
  ToastTitle,
  ToastDescription,
  ToastClose,
  ToastAction
};