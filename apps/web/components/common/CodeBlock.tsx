"use client";

import * as React from "react";

import {
  Check,
  Copy,
  Terminal,
  WrapText
} from "lucide-react";

import { cn } from "@/lib/utils";

import { Button } from "@/components/common/Button";

export interface CodeBlockProperties {
  readonly code: string;

  readonly language?: string;

  readonly title?: string;

  readonly lineNumbers?: boolean;

  readonly wrapLines?: boolean;

  readonly maxHeight?: string;

  readonly className?: string;
}

export function CodeBlock({
  code,
  language = "text",
  title,
  lineNumbers = true,
  wrapLines = false,
  maxHeight = "600px",
  className
}: CodeBlockProperties): React.ReactElement {
  const [copied, setCopied] =
    React.useState<boolean>(false);

  const [isWrapped, setIsWrapped] =
    React.useState<boolean>(wrapLines);

  const lines = React.useMemo(() => {
    return code.split("\n");
  }, [code]);

  const handleCopy = async (): Promise<void> => {
    try {
      await navigator.clipboard.writeText(code);

      setCopied(true);

      window.setTimeout(() => {
        setCopied(false);
      }, 2000);
    } catch (error) {
      console.error(
        "Failed to copy code block:",
        error
      );
    }
  };

  return (
    <div
      className={cn(
        "overflow-hidden rounded-xl border border-border",
        "bg-terminal text-terminal-foreground",
        "shadow-terminal",
        className
      )}
    >
      <div
        className={cn(
          "flex items-center justify-between",
          "border-b border-border",
          "bg-background/30 px-4 py-3"
        )}
      >
        <div
          className={cn(
            "flex items-center gap-3"
          )}
        >
          <div
            className={cn(
              "flex items-center gap-2"
            )}
          >
            <div className="h-2.5 w-2.5 rounded-full bg-red-500" />

            <div className="h-2.5 w-2.5 rounded-full bg-yellow-500" />

            <div className="h-2.5 w-2.5 rounded-full bg-green-500" />
          </div>

          <div
            className={cn(
              "flex items-center gap-2 text-sm"
            )}
          >
            <Terminal className="h-4 w-4" />

            {title ? (
              <span className="font-medium">
                {title}
              </span>
            ) : (
              <span className="font-medium">
                Code
              </span>
            )}

            <span
              className={cn(
                "rounded-md border border-border",
                "bg-muted/20 px-2 py-0.5",
                "text-xs uppercase tracking-wide",
                "text-muted-foreground"
              )}
            >
              {language}
            </span>
          </div>
        </div>

        <div
          className={cn(
            "flex items-center gap-2"
          )}
        >
          <Button
            variant="ghost"
            size="icon"
            onClick={() => {
              setIsWrapped((previous) => !previous);
            }}
            aria-label="Toggle line wrapping"
            className="h-8 w-8"
          >
            <WrapText className="h-4 w-4" />
          </Button>

          <Button
            variant="ghost"
            size="icon"
            onClick={handleCopy}
            aria-label="Copy code"
            className="h-8 w-8"
          >
            {copied ? (
              <Check className="h-4 w-4 text-audit-success" />
            ) : (
              <Copy className="h-4 w-4" />
            )}
          </Button>
        </div>
      </div>

      <div
        className={cn(
          "overflow-auto"
        )}
        style={{
          maxHeight
        }}
      >
        <pre
          className={cn(
            "min-w-full p-4 text-sm leading-6",
            isWrapped
              ? "whitespace-pre-wrap break-words"
              : "whitespace-pre"
          )}
        >
          <code>
            {lines.map((line, index) => {
              return (
                <div
                  key={`${index}-${line}`}
                  className={cn(
                    "group flex"
                  )}
                >
                  {lineNumbers ? (
                    <span
                      className={cn(
                        "mr-4 inline-block w-10 shrink-0",
                        "select-none text-right",
                        "text-muted-foreground/50"
                      )}
                    >
                      {index + 1}
                    </span>
                  ) : null}

                  <span
                    className={cn(
                      "flex-1"
                    )}
                  >
                    {line.length > 0
                      ? line
                      : "\u00A0"}
                  </span>
                </div>
              );
            })}
          </code>
        </pre>
      </div>
    </div>
  );
}

export default CodeBlock;