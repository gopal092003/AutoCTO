"use client";

import * as React from "react";

import ReactFlow, {
  Background,
  Controls,
  MiniMap,
  MarkerType,
  ReactFlowProvider,
  type Edge,
  type Node
} from "react-flow-renderer";

import { cn } from "@/lib/utils";

import WorkflowNode, {
  type WorkflowNodeData
} from "@/components/workflow/WorkflowNode";

import WorkflowEdge, {
  type WorkflowEdgeData
} from "@/components/workflow/WorkflowEdge";

export interface WorkflowCanvasProperties {
  readonly nodes: Node<WorkflowNodeData>[];

  readonly edges: Edge<WorkflowEdgeData>[];

  readonly className?: string;

  readonly fitView?: boolean;

  readonly interactive?: boolean;

  readonly minimap?: boolean;

  readonly controls?: boolean;

  readonly background?: boolean;

  readonly onNodeClick?: (
    node: Node<WorkflowNodeData>
  ) => void;

  readonly onEdgeClick?: (
    edge: Edge<WorkflowEdgeData>
  ) => void;
}

const nodeTypes = {
  workflowNode: WorkflowNode
};

const edgeTypes = {
  workflowEdge: WorkflowEdge
};

function WorkflowCanvasInternal({
  nodes,
  edges,
  className,
  fitView = true,
  interactive = true,
  minimap = true,
  controls = true,
  background = true,
  onNodeClick,
  onEdgeClick
}: WorkflowCanvasProperties): React.ReactElement {
  const normalizedEdges = React.useMemo(() => {
    return edges.map((edge) => {
      return {
        ...edge,

        type:
          edge.type ?? "workflowEdge",

        markerEnd: {
          type: MarkerType.ArrowClosed,

          width: 18,

          height: 18,

          color: "#3B82F6"
        },

        animated:
          edge.data?.status ===
          "RUNNING"
      };
    });
  }, [edges]);

  const normalizedNodes = React.useMemo(() => {
    return nodes.map((node) => {
      return {
        ...node,

        type:
          node.type ??
          "workflowNode"
      };
    });
  }, [nodes]);

  return (
    <div
      className={cn(
        "relative h-[900px] w-full overflow-hidden rounded-2xl",
        "border border-border bg-background/60",
        "backdrop-blur-sm",
        className
      )}
    >
      <ReactFlow
        fitView={fitView}
        nodes={normalizedNodes}
        edges={normalizedEdges}
        nodeTypes={nodeTypes}
        edgeTypes={edgeTypes}
        nodesDraggable={interactive}
        nodesConnectable={false}
        elementsSelectable={interactive}
        zoomOnScroll
        zoomOnPinch
        panOnScroll
        panOnDrag
        preventScrolling={false}
        attributionPosition="bottom-left"
        defaultZoom={1}
        minZoom={0.2}
        maxZoom={2}
        onNodeClick={(
          _event,
          node
        ) => {
          if (onNodeClick) {
            onNodeClick(
              node as Node<WorkflowNodeData>
            );
          }
        }}
        onEdgeClick={(
          _event,
          edge
        ) => {
          if (onEdgeClick) {
            onEdgeClick(
              edge as Edge<WorkflowEdgeData>
            );
          }
        }}
      >
        {background ? (
          <Background
            gap={32}
            size={1}
            color="rgba(255,255,255,0.06)"
          />
        ) : null}

        {controls ? (
          <Controls
            className={cn(
              "!border-border !bg-card",
              "!shadow-lg"
            )}
          />
        ) : null}

        {minimap ? (
          <MiniMap
            pannable
            zoomable
            nodeStrokeWidth={3}
            maskColor="rgba(2, 6, 23, 0.8)"
            className={cn(
              "!border !border-border",
              "!bg-card"
            )}
            nodeColor={(
              node
            ): string => {
              const status =
                (
                  node.data as WorkflowNodeData
                )?.status;

              switch (status) {
                case "RUNNING":
                  return "#3B82F6";

                case "COMPLETED":
                  return "#22C55E";

                case "FAILED":
                  return "#EF4444";

                case "ESCALATED":
                  return "#DC2626";

                case "PAUSED":
                  return "#F59E0B";

                case "PENDING":
                default:
                  return "#64748B";
              }
            }}
          />
        ) : null}
      </ReactFlow>

      <div
        className={cn(
          "pointer-events-none absolute left-4 top-4 z-20",
          "rounded-xl border border-border",
          "bg-card/90 px-4 py-3",
          "backdrop-blur-md"
        )}
      >
        <div
          className={cn(
            "space-y-2"
          )}
        >
          <h3
            className={cn(
              "text-sm font-semibold tracking-tight"
            )}
          >
            Workflow Runtime Canvas
          </h3>

          <p
            className={cn(
              "max-w-xs text-xs leading-6 text-muted-foreground"
            )}
          >
            Deterministic execution topology
            with governance-aware orchestration,
            audit traceability, rollback-safe
            state transitions, and operational
            escalation visibility.
          </p>
        </div>
      </div>
    </div>
  );
}

export function WorkflowCanvas(
  properties: WorkflowCanvasProperties
): React.ReactElement {
  return (
    <ReactFlowProvider>
      <WorkflowCanvasInternal
        {...properties}
      />
    </ReactFlowProvider>
  );
}

export default WorkflowCanvas;