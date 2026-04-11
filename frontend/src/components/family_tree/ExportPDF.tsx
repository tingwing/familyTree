import React, { useState } from "react";
import { Card, Button, Space, Radio, Select, Progress, message, Modal } from "antd";
import { FilePdfOutlined, DownloadOutlined, LoadingOutlined } from "@ant-design/icons";

interface ExportPDFProps {
  familyTreeId: string;
  onExport: (options: any) => void;
  exporting?: boolean;
}

const ExportPDF: React.FC<ExportPDFProps> = ({ familyTreeId, onExport, exporting = false }) => {
  const [modalOpen, setModalOpen] = useState(false);
  const [exportProgress, setExportProgress] = useState(0);

  const exportFormats = [
    { label: "层级图（垂直树）", value: "hierarchical" },
    { label: "层级图（水平树）", value: "horizontal" },
    { label: "辐射图", value: "radial" },
    { label: "成员列表", value: "members" },
    { label: "关系表", value: "relationships" },
  ];

  const [selectedFormat, setSelectedFormat] = useState("hierarchical");

  const handleExport = async () => {
    try {
      setExportProgress(0);
      setModalOpen(false);

      // Simulate export progress
      const interval = setInterval(() => {
        setExportProgress((prev) => {
          if (prev >= 100) {
            clearInterval(interval);
            return 100;
          }
          return prev + 10;
        });
      }, 200);

      // Wait a bit before simulating completion
      setTimeout(() => {
        clearInterval(interval);
        setExportProgress(100);
        message.success("PDF 导出成功！文件即将开始下载");
      }, 2000);

      await onExport({
        format: selectedFormat,
        familyTreeId,
        options: {
          includeWatermark: true,
          quality: "high",
        },
      });
    } catch (error) {
      console.error("Export error:", error);
      message.error("导出失败，请重试");
    }
  };

  const getFormatDescription = (format: string) => {
    const descriptions = {
      hierarchical: "标准的垂直树状结构，适合打印和分享",
      horizontal: "标准的水平树状结构，适合横向阅读",
      radial: "放射状结构，适合展示家族影响力",
      members: "成员列表格式，包含所有成员信息",
      relationships: "关系表格式，展示成员间关系",
    };
    return descriptions[format] || "标准格式";
  };

  return (
    <div>
      <Button
        type="primary"
        icon={<FilePdfOutlined />}
        onClick={() => setModalOpen(true)}
      >
        导出 PDF
      </Button>

      <Modal
        open={modalOpen}
        title={
          <Space>
            <FilePdfOutlined />
            <span>导出族谱 PDF</span>
          </Space>
        }
        onCancel={() => setModalOpen(false)}
        footer={[
          <Button key="back" onClick={() => setModalOpen(false)}>
            取消
          </Button>,
          <Button
            key="export"
            type="primary"
            onClick={handleExport}
            loading={exporting}
            disabled={exporting}
            icon={<DownloadOutlined />}
          >
            {exporting ? "导出中..." : "开始导出"}
          </Button>,
        ]}
        width={600}
      >
        <Space direction="vertical" style={{ width: "100%" }}>
          <div style={{ marginBottom: 16 }}>
            <strong>选择导出格式</strong>
          </div>
          <Radio.Group
            value={selectedFormat}
            onChange={(e) => setSelectedFormat(e.target.value)}
            style={{ width: "100%" }}
          >
            {exportFormats.map((format) => (
              <div key={format.value} style={{ marginBottom: 8 }}>
                <Radio value={format.value}>
                  <Space direction="vertical" size={0}>
                    <span>{format.label}</span>
                    <div style={{ fontSize: "12px", color: "#666", marginTop: 4 }}>
                      {getFormatDescription(format.value)}
                    </div>
                  </Space>
                </Radio>
              </div>
            ))}
          </Radio.Group>

          {exportProgress > 0 && exportProgress < 100 && (
            <div style={{ marginTop: 24 }}>
              <div style={{ marginBottom: 8 }}>
                <strong>正在导出 PDF...</strong>
              </div>
              <Progress percent={exportProgress} status="active" />
              <div style={{ fontSize: "12px", color: "#666", marginTop: 8 }}>
                请稍候，PDF 文件生成中...
              </div>
            </div>
          )}

          <div
            style={{
              marginTop: 16,
              padding: "12px",
              backgroundColor: "#f5f5f5",
              borderRadius: "4px",
            }}
          >
            <div style={{ fontSize: "12px" }}>
              <strong>说明</strong>：
            </div>
            <ul style={{ fontSize: "12px", color: "#666", lineHeight: "1.6", paddingLeft: 20 }}>
              <li>导出的 PDF 文件将包含完整的族谱信息</li>
              <li>文件名格式：familytree_日期_格式.pdf</li>
              <li>下载后可直接打开或分享</li>
              <li>如遇到水印，说明您的订阅等级为免费版</li>
            </ul>
          </div>
        </Space>
      </Modal>
    </div>
  );
};

export default ExportPDF;
