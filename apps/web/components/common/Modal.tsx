"use client";

import * as React from "react";

import * as Dialog from "@radix-ui/react-dialog";

import { X } from "lucide-react";

import { cn } from "@/lib/utils";

export interface ModalProperties {
  readonly open: boolean;

  readonly onOpenChange: (open: boolean) => void;

  readonly title?: string;

  readonly description?: string;

  readonly children: React.ReactNode;

  readonly footer?: React.ReactNode;

  readonly className?: string;

  readonly contentClassName?: string;

  readonly closeOnOverlayClick?: boolean;

  readonly showCloseButton?: boolean;
}

export function Modal({
  open,
  onOpenChange,
  title,
  description,
  children,
  footer,
  className,
  contentClassName,
  closeOnOverlayClick = true,
  showCloseButton = true
}: ModalProperties): React.ReactElement {
  return (
    <Dialog.Root
      open={open}
      onOpenChange={onOpenChange}
    >
      <Dialog.Portal>
        <Dialog.Overlay
          className={cn(
            "fixed inset-0 z-50",
            "bg-black/70 backdrop-blur-sm",
            "animate-in fade-in duration-200"
          )}
        />

        <Dialog.Content
          onPointerDownOutside={(event) => {
            if (!closeOnOverlayClick) {
              event.preventDefault();
            }
          }}
          className={cn(
            "fixed left-1/2 top-1/2 z-50",
            "w-[95vw] max-w-2xl",
            "-translate-x-1/2 -translate-y-1/2",
            "rounded-xl border border-border",
            "bg-card text-card-foreground",
            "shadow-2xl",
            "outline-none",
            "animate-in fade-in zoom-in-95 duration-200",
            className
          )}
        >
          <div
            className={cn(
              "flex flex-col",
              contentClassName
            )}
          >
            {(title || description || showCloseButton) && (
              <div
                className={cn(
                  "flex items-start justify-between",
                  "border-b border-border",
                  "px-6 py-5"
                )}
              >
                <div className="space-y-1">
                  {title ? (
                    <Dialog.Title
                      className={cn(
                        "text-lg font-semibold tracking-tight"
                      )}
                    >
                      {title}
                    </Dialog.Title>
                  ) : null}

                  {description ? (
                    <Dialog.Description
                      className={cn(
                        "text-sm text-muted-foreground"
                      )}
                    >
                      {description}
                    </Dialog.Description>
                  ) : null}
                </div>

                {showCloseButton ? (
                  <Dialog.Close
                    className={cn(
                      "rounded-md p-2",
                      "text-muted-foreground",
                      "transition-colors duration-200",
                      "hover:bg-muted hover:text-foreground",
                      "focus:outline-none",
                      "focus:ring-2 focus:ring-ring"
                    )}
                    aria-label="Close modal"
                  >
                    <X className="h-4 w-4" />
                  </Dialog.Close>
                ) : null}
              </div>
            )}

            <div
              className={cn(
                "px-6 py-6"
              )}
            >
              {children}
            </div>

            {footer ? (
              <div
                className={cn(
                  "flex items-center justify-end gap-3",
                  "border-t border-border",
                  "bg-muted/20",
                  "px-6 py-4"
                )}
              >
                {footer}
              </div>
            ) : null}
          </div>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}

export default Modal;