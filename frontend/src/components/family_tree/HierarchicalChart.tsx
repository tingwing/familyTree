import React from "react";
import { Tree } from "antd";
import type { DataNode, TreeProps } from "antd/es/tree";

interface HierarchicalChartProps extends TreeProps {
  data: DataNode[];
  onNodeClick?: (node: DataNode) => void;
}

const HierarchicalChart: React.FC<HierarchicalChartProps> = ({
  data,
  onNodeClick,
}) => {
  const handleNodeClick = (node: DataNode) => {
    if (onNodeClick) {
      onNodeClick(node);
    }
  };

  return (
    <div style={{ padding: "20px" }}>
      <Tree
        showLine
        treeData={data}
        defaultExpandAll
        onSelect={(selectedKeys, { selectedNodes }) => {
          if (selectedNodes.length > 0) {
            handleNodeClick(selectedNodes[0] as DataNode);
          }
        }}
        titleRender={(nodeData) => (
          <span style={{ fontSize: "14px" }}>
            {nodeData.title}
          </span>
        )}
      />
    </div>
  );
};

export default HierarchicalChart;
