import React from "react";
import { Card, Typography, Tag, Button, Space } from "antd";
import {
  TeamOutlined,
  EyeOutlined,
  LockOutlined,
  GlobalOutlined,
} from "@ant-design/icons";

const { Text, Paragraph } = Typography;

interface FamilyTreeCardProps {
  familyTree: {
    id: string;
    name: string;
    familyName: string;
    description?: string;
    privacyLevel: string;
    memberCount?: number;
    createdAt: string;
    updatedAt: string;
  };
  onJoin?: () => void;
}

const FamilyTreeCard: React.FC<FamilyTreeCardProps> = ({
  familyTree,
  onJoin,
}) => {
  const getPrivacyIcon = (level: string) => {
    switch (level) {
      case "public":
        return <GlobalOutlined style={{ color: "#52c41a" }} />;
      case "private":
        return <LockOutlined style={{ color: "#faad14" }} />;
      case "restricted":
        return <TeamOutlined style={{ color: "#1890ff" }} />;
      default:
        return <LockOutlined />;
    }
  };

  const getPrivacyLabel = (level: string) => {
    const labels: Record<string, string> = {
      public: "公开",
      private: "私有",
      restricted: "受限",
    };
    return labels[level] || level;
  };

  return (
    <Card
      hoverable
      style={{ height: "100%" }}
      actions={
        onJoin ? [
          <Button
            type="primary"
            size="small"
            block
            icon={<EyeOutlined />}
            onClick={onJoin}
          >
            查看详情
          </Button>,
        ]
      : undefined
      }
    >
      <Card.Meta
        title={
          <Space>
            <Text strong style={{ fontSize: "16px" }}>
              {familyTree.name}
            </Text>
            <Tag icon={getPrivacyIcon(familyTree.privacyLevel)}>
              {getPrivacyLabel(familyTree.privacyLevel)}
            </Tag>
          </Space>
        }
        description={
          <>
            <Text type="secondary" style={{ display: "block", marginBottom: 8 }}>
              {familyTree.familyName}氏族谱
            </Text>
            <Paragraph
              ellipsis={{ rows: 2 }}
              style={{ marginBottom: 12, minHeight: "42px" }}
            >
              {familyTree.description || "暂无描述"}
            </Paragraph>
            <Space direction="vertical" size="small" style={{ width: "100%" }}>
              <Text type="secondary" style={{ fontSize: "12px" }}>
                <TeamOutlined /> 成员数: {familyTree.memberCount || 0}
              </Text>
              <Text type="secondary" style={{ fontSize: "12px" }}>
                创建于: {new Date(familyTree.createdAt).toLocaleDateString()}
              </Text>
            </Space>
          </>
        }
      />
    </Card>
  );
};

export default FamilyTreeCard;
