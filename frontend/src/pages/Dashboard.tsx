import React from "react";
import {
  Row,
  Col,
  Card,
  Typography,
  Button,
  Statistic,
  Space,
  List,
  Tag,
} from "antd";
import {
  PlusOutlined,
  FileTextOutlined,
  TeamOutlined,
  ClockCircleOutlined,
} from "@ant-design/icons";
import { useNavigate } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { getFamilyTrees } from "../services/family_trees";
import { familyTreeKeys } from "../store/family_tree";

const { Title, Text, Paragraph } = Typography;

const Dashboard: React.FC = () => {
  const navigate = useNavigate();

  const {
    data: familyTrees,
    isLoading,
    error,
  } = useQuery({
    queryKey: familyTreeKeys.all,
    queryFn: getFamilyTrees,
  });

  const handleCreateFamilyTree = () => {
    navigate("/family-trees/create");
  };

  const handleViewFamilyTree = (familyTreeId: string) => {
    navigate(`/family-trees/${familyTreeId}`);
  };

  if (isLoading) {
    return <div>Loading...</div>;
  }

  if (error) {
    return <div>Error loading family trees</div>;
  }

  const totalMembers = familyTrees?.reduce(
    (sum, tree) => sum + (tree.memberCount || 0),
    0
  );

  return (
    <div style={{ padding: "24px" }}>
      <Row gutter={[24, 24]}>
        {/* Welcome Section */}
        <Col xs={24}>
          <Card>
            <Title level={2}>欢迎回来！</Title>
            <Paragraph>
              这是您的家族谱管理控制台。您可以创建和管理您的家族谱，添加家族成员，查看历史记录，并导出族谱文档。
            </Paragraph>
            <Space>
              <Button
                type="primary"
                icon={<PlusOutlined />}
                onClick={handleCreateFamilyTree}
              >
                创建新族谱
              </Button>
              <Button
                icon={<FileTextOutlined />}
                onClick={() => navigate("/family-trees")}
              >
                查看所有族谱
              </Button>
            </Space>
          </Card>
        </Col>

        {/* Statistics */}
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="族谱数量"
              value={familyTrees?.length || 0}
              prefix={<FileTextOutlined />}
              valueStyle={{ color: "#3f8600" }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="成员总数"
              value={totalMembers}
              prefix={<TeamOutlined />}
              valueStyle={{ color: "#1890ff" }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="最近更新"
              value={familyTrees?.[0]?.updatedAt ? "今天" : "-"}
              prefix={<ClockCircleOutlined />}
              valueStyle={{ color: "#cf1322" }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="导出次数"
              value={0}
              valueStyle={{ color: "#722ed1" }}
            />
          </Card>
        </Col>

        {/* Recent Family Trees */}
        <Col xs={24}>
          <Card
            title="最近族谱"
            extra={
              <Button type="link" onClick={() => navigate("/family-trees")}>
                查看全部
              </Button>
            }
          >
            {familyTrees && familyTrees.length > 0 ? (
              <List
                grid={{
                  gutter: 16,
                  xs: 1,
                  sm: 2,
                  md: 3,
                  lg: 4,
                  xl: 4,
                  xxl: 6,
                }}
                dataSource={familyTrees.slice(0, 6)}
                renderItem={(familyTree) => (
                  <List.Item>
                    <Card
                      hoverable
                      onClick={() => handleViewFamilyTree(familyTree.id)}
                      style={{ height: "100%" }}
                    >
                      <Card.Meta
                        title={familyTree.name}
                        description={
                          <>
                            <Text type="secondary">
                              {familyTree.familyName}氏族谱
                            </Text>
                            <br />
                            <Space>
                              <Tag color="blue">
                                {familyTree.memberCount} 人
                              </Tag>
                              <Tag>{familyTree.privacyLevel}</Tag>
                            </Space>
                          </>
                        }
                      />
                    </Card>
                  </List.Item>
                )}
              />
            ) : (
              <div style={{ textAlign: "center", padding: "40px" }}>
                <Text type="secondary">
                  您还没有创建任何族谱，点击"创建新族谱"开始吧！
                </Text>
              </div>
            )}
          </Card>
        </Col>

        {/* Quick Actions */}
        <Col xs={24}>
          <Card title="快速操作">
            <Row gutter={[16, 16]}>
              <Col xs={12} sm={6}>
                <Card
                  hoverable
                  onClick={handleCreateFamilyTree}
                  style={{ textAlign: "center" }}
                >
                  <PlusOutlined style={{ fontSize: "32px", marginBottom: 8 }} />
                  <div>创建族谱</div>
                </Card>
              </Col>
              <Col xs={12} sm={6}>
                <Card
                  hoverable
                  onClick={() => navigate("/family-trees/search")}
                  style={{ textAlign: "center" }}
                >
                  <TeamOutlined
                    style={{ fontSize: "32px", marginBottom: 8 }}
                  />
                  <div>搜索族谱</div>
                </Card>
              </Col>
              <Col xs={12} sm={6}>
                <Card
                  hoverable
                  onClick={() => navigate("/settings")}
                  style={{ textAlign: "center" }}
                >
                  <FileTextOutlined
                    style={{ fontSize: "32px", marginBottom: 8 }}
                  />
                  <div>设置</div>
                </Card>
              </Col>
              <Col xs={12} sm={6}>
                <Card
                  hoverable
                  onClick={() => navigate("/help")}
                  style={{ textAlign: "center" }}
                >
                  <ClockCircleOutlined
                    style={{ fontSize: "32px", marginBottom: 8 }}
                  />
                  <div>帮助</div>
                </Card>
              </Col>
            </Row>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default Dashboard;
