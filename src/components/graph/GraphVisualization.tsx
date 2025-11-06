"use client";

import React, { useState, useEffect, useCallback } from "react";
import {
  ReactFlow,
  ReactFlowProvider,
  addEdge,
  ConnectionLineType,
  Background,
  BackgroundVariant,
} from "@xyflow/react";
import dagre from "dagre";
import "@xyflow/react/dist/style.css";

type NodeInput = { id: string | number; label?: string; color?: string } & Record<string, any>;
type EdgeInput = { source: string | number; target: string | number; label?: string; color?: string } & Record<string, any>;

const dagreLayout = (nodes: NodeInput[], edges: EdgeInput[]) => {
  const dagreGraph = new dagre.graphlib.Graph();
  dagreGraph.setDefaultEdgeLabel(() => ({}));
  dagreGraph.setGraph({ rankdir: "TB", ranksep: 200 });

  nodes.forEach((node) => {
    dagreGraph.setNode(String(node.id), { width: 150, height: 50 });
  });

  edges.forEach((edge) => {
    dagreGraph.setEdge(String(edge.source), String(edge.target));
  });

  dagre.layout(dagreGraph);

  const updatedNodes = nodes.map((node) => {
    const nodeWithPosition = dagreGraph.node(String(node.id));
    const resolvedColor = node.color === "black" ? "white" : node.color;
    return {
      ...node,
      position: {
        x: nodeWithPosition.x - nodeWithPosition.width,
        y: nodeWithPosition.y - nodeWithPosition.height,
      },
      type: "default" as const,
      style: {
        backgroundColor: resolvedColor || "#f0f0f0",
        color: "black",
        padding: "10px",
        borderRadius: "5px",
        border: "1px solid #ccc",
        width: 150,
      },
    };
  });

  return { nodes: updatedNodes, edges };
};

export default function GraphVisualization({ data }: { data: { nodes: NodeInput[]; edges: EdgeInput[] } }) {
  const [nodes, setNodes] = useState<any[]>([]);
  const [edges, setEdges] = useState<any[]>([]);

  useEffect(() => {
    if (data && Array.isArray(data.nodes) && Array.isArray(data.edges)) {
      const { nodes: layoutNodes, edges: layoutEdges } = dagreLayout(data.nodes, data.edges);

      const formattedEdges = layoutEdges.map((edge: EdgeInput) => ({
        id: `${edge.source}-${edge.target}`,
        source: String(edge.source),
        target: String(edge.target),
        type: "default",
        label: edge.label,
        style: {
          stroke: edge.color || "black",
          strokeWidth: 2,
        },
      }));

      const formattedNodes = layoutNodes.map((node: any) => ({
        id: String(node.id),
        data: { label: node.label },
        position: node.position,
        type: node.type || "default",
        style: node.style,
      }));

      setNodes(formattedNodes);
      setEdges(formattedEdges);
    }
  }, [data]);

  const onConnect = useCallback(
    (params: any) => setEdges((eds) => addEdge({ ...params, type: "default" }, eds)),
    [],
  );

  return (
    <div style={{ height: "100%", width: "100%", backgroundColor: "white" }}>
      {nodes.length > 0 && (
        <ReactFlowProvider>
          <ReactFlow
            nodes={nodes}
            edges={edges}
            onConnect={onConnect}
            connectionLineType={ConnectionLineType.SmoothStep}
            fitView
            attributionPosition="top-right"
            nodesDraggable={false}
            edgesFocusable={true}
            elementsSelectable={true}
            zoomOnScroll={true}
          >
            <Background variant={BackgroundVariant.Dots} />
          </ReactFlow>
        </ReactFlowProvider>
      )}
    </div>
  );
}


