import React from "react";
import { Tree } from "antd";
import type { DataNode } from "antd/es/tree";

interface HierarchicalChartProps {
  data: any;
  onNodeClick?: (node: DataNode) => void;
}

function nodesToTreeData(nodes: any[], edges: any[]): DataNode[] {
  if (!nodes || nodes.length === 0) return [];

  const nodeMap = new Map<string, any>();
  nodes.forEach((n) => nodeMap.set(n.id, { ...n, children: [] }));

  const childIds = new Set<string>();
  edges?.forEach((e) => {
    const parent = nodeMap.get(e.from);
    const child = nodeMap.get(e.to);
    if (parent && child) {
      parent.children.push(child);
      childIds.add(e.to);
    }
  });

  const roots = nodes.filter((n) => !childIds.has(n.id)).map((n) => nodeMap.get(n.id));

  function toDataNode(node: any): DataNode {
    return {
      key: node.id,
      title: node.name || node.id,
      children: (node.children || []).map(toDataNode),
    };
  }

  return roots.length > 0 ? roots.map(toDataNode) : nodes.map((n) => ({ key: n.id, title: n.name || n.id }));
}

const HierarchicalChart: React.FC<HierarchicalChartProps> = ({
  data,
  onNodeClick,
}) => {
  const treeData: DataNode[] = React.useMemo(() => {
    if (!data) return [];
    if (Array.isArray(data)) return data;
    if (data.nodes) return nodesToTreeData(data.nodes, data.edges || []);
    return [];
  }, [data]);

  const handleNodeClick = (node: DataNode) => {
    if (onNodeClick) {
      onNodeClick(node);
    }
  };

  return (
    <div style={{ padding: "20px" }}>
      <Tree
        showLine
        treeData={treeData}
        defaultExpandAll
        onSelect={(selectedKeys, { selectedNodes }) => {
          if (selectedNodes.length > 0) {
            handleNodeClick(selectedNodes[0] as DataNode);
          }
        }}
        titleRender={(nodeData) => (
          <span style={{ fontSize: "14px" }}>
            {nodeData.title as React.ReactNode}
          </span>
        )}
      />
    </div>
  );
};

export default HierarchicalChart;
