import {
  Loader2
} from "lucide-react";

import {
  cn
} from "@/lib/utils";

export default function Loading():
  React.ReactElement {
  return (
    <div
      className={cn(
        "relative flex min-h-screen items-center justify-center overflow-hidden"
      )}
    >
      <div
        className={cn(
          "absolute inset-0"
        )}
      >
        <div
          className={cn(
            "absolute inset-0 bg-[radial-gradient(circle_at_top,rgba(59,130,246,0.15),transparent_45%)]"
          )}
        />

        <div
          className={cn(
            "absolute left-1/2 top-1/2 h-[500px] w-[500px] -translate-x-1/2 -translate-y-1/2 rounded-full bg-primary/10 blur-3xl"
          )}
        />
      </div>

      <div
        className={cn(
          "relative z-10 flex w-full max-w-lg flex-col items-center justify-center gap-8 rounded-[32px] border border-border bg-card/70 p-12 shadow-2xl backdrop-blur-xl"
        )}
      >
        <div
          className={cn(
            "relative flex h-24 w-24 items-center justify-center"
          )}
        >
          <div
            className={cn(
              "absolute inset-0 rounded-full border border-primary/20"
            )}
          />

          <div
            className={cn(
              "absolute inset-2 rounded-full border border-primary/10"
            )}
          />

          <div
            className={cn(
              "absolute inset-0 animate-ping rounded-full bg-primary/5"
            )}
          />

          <div
            className={cn(
              "relative flex h-16 w-16 items-center justify-center rounded-2xl border border-primary/20 bg-primary/10"
            )}
          >
            <Loader2
              className={cn(
                "h-8 w-8 animate-spin text-primary"
              )}
            />
          </div>
        </div>

        <div
          className={cn(
            "space-y-4 text-center"
          )}
        >
          <div
            className={cn(
              "text-3xl font-black tracking-tight"
            )}
          >
            Initializing AutoCTO
          </div>

          <p
            className={cn(
              "mx-auto max-w-md text-sm leading-8 text-muted-foreground"
            )}
          >
            Starting deterministic orchestration runtime,
            validating governance policies,
            synchronizing agent execution layers,
            and restoring audit-safe operational state.
          </p>
        </div>

        <div
          className={cn(
            "grid w-full grid-cols-1 gap-3"
          )}
        >
          {[
            "ExecutionPolicyEngine validation",
            "Guardrail enforcement synchronization",
            "Workflow orchestration bootstrap",
            "Audit evidence subsystem recovery"
          ].map(
            (
              item
            ) => {
              return (
                <div
                  key={
                    item
                  }
                  className={cn(
                    "flex items-center gap-4 rounded-2xl border border-border bg-background/50 px-5 py-4"
                  )}
                >
                  <div
                    className={cn(
                      "flex h-8 w-8 items-center justify-center rounded-full bg-primary/10"
                    )}
                  >
                    <Loader2
                      className={cn(
                        "h-4 w-4 animate-spin text-primary"
                      )}
                    />
                  </div>

                  <div
                    className={cn(
                      "text-sm font-medium"
                    )}
                  >
                    {item}
                  </div>
                </div>
              );
            }
          )}
        </div>

        <div
          className={cn(
            "flex flex-wrap items-center justify-center gap-3 pt-2"
          )}
        >
          <div
            className={cn(
              "rounded-full border border-emerald-500/20 bg-emerald-500/10 px-3 py-1.5"
            )}
          >
            <span
              className={cn(
                "text-xs font-medium text-emerald-400"
              )}
            >
              Governance Active
            </span>
          </div>

          <div
            className={cn(
              "rounded-full border border-primary/20 bg-primary/10 px-3 py-1.5"
            )}
          >
            <span
              className={cn(
                "text-xs font-medium text-primary"
              )}
            >
              Deterministic Runtime
            </span>
          </div>

          <div
            className={cn(
              "rounded-full border border-border bg-background/60 px-3 py-1.5"
            )}
          >
            <span
              className={cn(
                "text-xs font-medium text-muted-foreground"
              )}
            >
              Audit Traceability Enabled
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}