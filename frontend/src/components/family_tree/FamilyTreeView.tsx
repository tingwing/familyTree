import React from "react";
import { Card, Radio, Space, Button, Spin, Typography } from "antd";
import {
  FullscreenOutlined,
  ZoomInOutlined,
  ZoomOutOutlined,
  DownloadOutlined,
} from "@ant-design/icons";
import { useQuery } from "@tanstack/react-query";

import { useVisualizationStore } from "../../store/visualization";
import {
  useHierarchicalVisualization,
  useRadialVisualization,
  useVerticalVisualization,
  useHorizontalVisualization,
} from "../../store/visualization";

import HierarchicalChart from "./HierarchicalChart";
import RadiationChart from "./RadiationChart";
import VerticalLayout from "./VerticalLayout";
import HorizontalLayout from "./HorizontalLayout";

const { Title, Text } = Typography;

interface FamilyTreeViewProps {
  familyTreeId: string;
}

const FamilyTreeView: React.FC<FamilyTreeViewProps> = ({ familyTreeId }) => {
  const {
    currentFormat,
    setCurrentFormat,
    data,
    setData,
    isLoading,
    setIsLoading,
    error,
    setError,
    showPhotos,
    setShowPhotos,
    showDetails,
    setShowDetails,
    showDates,
    setShowDates,
    zoom,
    setZoom,
    pan,
    setPan,
  } = useVisualizationStore();

  // Query based on current format
  const {
    data: hierarchicalData,
    isLoading: hierarchicalLoading,
    error: hierarchicalError,
  } = useHierarchicalVisualization(familyTreeId);
  const {
    data: radialData,
    isLoading: radialLoading,
    error: radialError,
  } = useRadialVisualization(familyTreeId);
  const {
    data: verticalData,
    isLoading: verticalLoading,
    error: verticalError,
  } = useVerticalVisualization(familyTreeId);
  const {
    data: horizontalData,
    isLoading: horizontalLoading,
    error: horizontalError,
  } = useHorizontalVisualization(familyTreeId);

  // Update store based on current format
  React.useEffect(() => {
    setIsLoading(true);
    setError(null);

    let visualizationData;
    switch (currentFormat) {
      case "hierarchical":
        visualizationData = hierarchicalData;
        break;
      case "radial":
        visualizationData = radialData;
        break;
      case "vertical":
        visualizationData = verticalData;
        break;
      case "horizontal":
        visualizationData = horizontalData;
        break;
    }

    if (visualizationData) {
      setData(visualizationData);
      setIsLoading(false);
    }

    const currentError =
      (currentFormat === "hierarchical" && hierarchicalError) ||
      (currentFormat === "radial" && radialError) ||
      (currentFormat === "vertical" && verticalError) ||
      (currentFormat === "horizontal" && horizontalError);

    if (currentError) {
      const errMsg = (currentError as any)?.message || "";
      if (errMsg.includes("No members found") || errMsg.includes("Not Found")) {
        setData(null);
        setError(null);
      } else {
        setError("加载可视化数据失败");
      }
      setIsLoading(false);
    }
  }, [
    currentFormat,
    hierarchicalData,
    radialData,
    verticalData,
    horizontalData,
    hierarchicalError,
    radialError,
    verticalError,
    horizontalError,
    setData,
    setIsLoading,
    setError,
  ]);

  const handleFormatChange = (e: any) => {
    setCurrentFormat(e.target.value);
  };

  const handleZoomIn = () => {
    setZoom(Math.min(zoom * 1.2, 3));
  };

  const handleZoomOut = () => {
    setZoom(Math.max(zoom / 1.2, 0.5));
  };

  const handleResetView = () => {
    setZoom(1);
    setPan({ x: 0, y: 0 });
  };

  const handleExport = () => {
    // TODO: Implement export functionality
    console.log("Export visualization");
  };

  const renderVisualization = () => {
    switch (currentFormat) {
      case "hierarchical":
        return <HierarchicalChart data={data} />;
      case "radial":
        return <RadiationChart data={data} />;
      case "vertical":
        return <VerticalLayout data={data} />;
      case "horizontal":
        return <HorizontalLayout data={data} />;
      default:
        return null;
    }
  };

  return (
    <Card
      title="家族树视图"
      extra={
        <Space>
          <Radio.Group value={currentFormat} onChange={handleFormatChange}>
            <Radio.Button value="hierarchical">层级</Radio.Button>
            <Radio.Button value="radial">辐射</Radio.Button>
            <Radio.Button value="vertical">垂直</Radio.Button>
            <Radio.Button value="horizontal">水平</Radio.Button>
          </Radio.Group>
        </Space>
      }
    >
      <div style={{ marginBottom: 16 }}>
        <Space>
          <Button
            icon={<ZoomInOutlined />}
            onClick={handleZoomIn}
            disabled={zoom >= 3}
          >
            放大
          </Button>
          <Button
            icon={<ZoomOutOutlined />}
            onClick={handleZoomOut}
            disabled={zoom <= 0.5}
          >
            缩小
          </Button>
          <Button onClick={handleResetView}>重置</Button>
          <Button icon={<FullscreenOutlined />}>全屏</Button>
          <Button icon={<DownloadOutlined />} onClick={handleExport}>
            导出
          </Button>
          <Button onClick={() => setShowPhotos(!showPhotos)}>
            {showPhotos ? "隐藏" : "显示"}照片
          </Button>
          <Button onClick={() => setShowDetails(!showDetails)}>
            {showDetails ? "隐藏" : "显示"}详情
          </Button>
          <Button onClick={() => setShowDates(!showDates)}>
            {showDates ? "隐藏" : "显示"}日期
          </Button>
        </Space>
      </div>

      {isLoading ? (
        <div style={{ textAlign: "center", padding: "40px" }}>
          <Spin size="large" />
          <div style={{ marginTop: 16 }}>
            <Text type="secondary">加载中...</Text>
          </div>
        </div>
      ) : error ? (
        <div style={{ textAlign: "center", padding: "40px" }}>
          <Text type="danger">加载失败: {error}</Text>
        </div>
      ) : !data || (data.nodes && data.nodes.length === 0) ? (
        <div style={{ textAlign: "center", padding: "60px 20px" }}>
          <Text type="secondary" style={{ fontSize: 16 }}>
            该族谱暂无成员，请先在"成员列表"中添加成员
          </Text>
        </div>
      ) : (
        <div
          style={{
            transform: `scale(${zoom}) translate(${pan.x}px, ${pan.y}px)`,
            transformOrigin: "center",
            transition: "transform 0.3s ease",
          }}
        >
          {renderVisualization()}
        </div>
      )}

      {data && data.metadata && (
        <div style={{ marginTop: 16, borderTop: "1px solid #f0f0f0", paddingTop: 16 }}>
          <Space>
            <Text type="secondary">
              成员: {data.metadata.totalNodes || data.metadata.totalMembers}
            </Text>
            <Text type="secondary">
              关系: {data.metadata.totalEdges}
            </Text>
            <Text type="secondary">
              代数: {data.metadata.totalGenerations || data.metadata.maxGeneration}
            </Text>
          </Space>
        </div>
      )}
    </Card>
  );
};

export default FamilyTreeView;
