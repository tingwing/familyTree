import React from "react";
import {
  Row,
  Col,
  Card,
  Typography,
  Button,
  Space,
  Tag,
  Empty,
} from "antd";
import {
  PlusOutlined,
  SettingOutlined,
  EyeOutlined,
} from "@ant-design/icons";
import { useNavigate } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";

import { useFamilyTrees } from "../store/family_tree";
import { useUserPermissions } from "../store/permissions";

const { Title, Text } = Typography;

const MyFamilyTrees: React.FC = () => {
  const navigate = useNavigate();

  const { data: familyTrees, isLoading, error } = useFamilyTrees();

  // Get permissions for each family tree
  const { data: permissions } = useUserPermissions("current-user-id");

  const handleCreateFamilyTree = () => {
    navigate("/family-trees/create");
  };

  const handleViewFamilyTree = (familyTreeId: string) => {
    navigate(`/family-trees/${familyTreeId}`);
  };

  const handleSettings = (familyTreeId: string, e: React.MouseEvent) => {
    e.stopPropagation();
    navigate(`/family-trees/${familyTreeId}/settings`);
  };

  if (isLoading) {
    return <div>Loading...</div>;
  }

  if (error) {
    return <div>Error loading family trees</div>;
  }

  const userFamilyTrees = permissions?.family_trees || [];

  return (
    <div style={{ padding: "24px" }}>
      <Row gutter={[24, 24]} align="middle" style={{ marginBottom: 24 }}>
        <Col xs={24} sm={16}>
          <Title level={2}>我的族谱</Title>
          <Text type="secondary">管理您有权访问的所有族谱</Text>
        </Col>
        <Col xs={24} sm={8} style={{ textAlign: "right" }}>
          <Button
            type="primary"
            icon={<PlusOutlined />}
            onClick={handleCreateFamilyTree}
          >
            创建新族谱
          </Button>
        </Col>
      </Row>

      <Row gutter={[24, 24]}>
        {userFamilyTrees.length > 0 ? (
          userFamilyTrees.map((ft) => (
            <Col xs={24} sm={12} md={8} lg={6} key={ft.family_tree_id}>
              <Card
                hoverable
                onClick={() => handleViewFamilyTree(ft.family_tree_id)}
                style={{ height: "100%" }}
                extra={
                  <Button
                    type="text"
                    icon={<SettingOutlined />}
                    onClick={(e) => handleSettings(ft.family_tree_id, e)}
                  />
                }
              >
                <Card.Meta
                  title={
                    <div>
                      <div style={{ fontWeight: 500 }}>
                        {familyTrees?.find((t) => t.id === ft.family_tree_id)?.name || "未知族谱"}
                      </div>
                      <Tag color={getRoleColor(ft.role)} style={{ marginTop: 8 }}>
                        {getRoleLabel(ft.role)}
                      </Tag>
                    </div>
                  }
                  description={
                    <>
                      <Text type="secondary" ellipsis>
                        {familyTrees?.find((t) => t.id === ft.family_tree_id)?.description || "暂无描述"}
                      </Text>
                      <div style={{ marginTop: 12 }}>
                        <Space direction="vertical" size="small" style={{ width: "100%" }}>
                          <Text type="secondary" style={{ fontSize: "12px" }}>
                            成员数: {familyTrees?.find((t) => t.id === ft.family_tree_id)?.memberCount || 0}
                          </Text>
                          <Button
                            type="link"
                            size="small"
                            icon={<EyeOutlined />}
                            onClick={(e) => {
                              e.stopPropagation();
                              handleViewFamilyTree(ft.family_tree_id);
                            }}
                          >
                            查看
                          </Button>
                        </Space>
                      </div>
                    </>
                  }
                />
              </Card>
            </Col>
          ))
        ) : (
          <Col xs={24}>
            <Card>
              <Empty
                description="您还没有加入任何族谱"
                image={Empty.PRESENTED_IMAGE_SIMPLE}
              >
                <Button
                  type="primary"
                  icon={<PlusOutlined />}
                  onClick={handleCreateFamilyTree}
                >
                  创建族谱
                </Button>
                <Button
                  style={{ marginLeft: 8 }}
                  onClick={() => navigate("/family-trees/search")}
                >
                  搜索族谱
                </Button>
              </Empty>
            </Card>
          </Col>
        )}
      </Row>
    </div>
  );
};

function getRoleLabel(role: string): string {
  const roleLabels: Record<string, string> = {
    owner: "所有者",
    admin: "管理员",
    editor: "编辑者",
    viewer: "查看者",
    guest: "访客",
  };
  return roleLabels[role] || role;
}

function getRoleColor(role: string): string {
  const roleColors: Record<string, string> = {
    owner: "red",
    admin: "orange",
    editor: "blue",
    viewer: "green",
    guest: "default",
  };
  return roleColors[role] || "default";
}

export default MyFamilyTrees;
