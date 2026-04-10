import React from "react";
import {
  Row,
  Col,
  Card,
  Typography,
  Tabs,
  Empty,
  Badge,
} from "antd";
import { BellOutlined, CheckCircleOutlined, CloseCircleOutlined, ClockCircleOutlined } from "@ant-design/icons";
import { useQuery } from "@tanstack/react-query";

import { useJoinRequests } from "../store/join_request";
import JoinRequestCard from "../components/join/JoinRequestCard";

const { Title, Text } = Typography;

const JoinRequestsPage: React.FC = () => {
  const [activeTab, setActiveTab] = React.useState("pending");

  const { data: allRequests, isLoading, error } = useJoinRequests();

  const filteredRequests = React.useMemo(() => {
    if (!allRequests) return { pending: [], approved: [], rejected: [] };

    return {
      pending: allRequests.filter((req) => req.status === "pending"),
      approved: allRequests.filter((req) => req.status === "approved"),
      rejected: allRequests.filter((req) => req.status === "rejected"),
    };
  }, [allRequests]);

  const handleRefresh = () => {
    window.location.reload();
  };

  const tabItems = [
    {
      key: "pending",
      label: (
        <Badge count={filteredRequests.pending.length} showZero>
          <span>待审核</span>
        </Badge>
      ),
      children: filteredRequests.pending.length > 0 ? (
        filteredRequests.pending.map((request) => (
          <JoinRequestCard key={request.id} request={request} />
        ))
      ) : (
        <Empty description="没有待审核的加入请求" />
      ),
    },
    {
      key: "approved",
      label: "已批准",
      children: filteredRequests.approved.length > 0 ? (
        filteredRequests.approved.map((request) => (
          <JoinRequestCard key={request.id} request={request} />
        ))
      ) : (
        <Empty description="没有已批准的加入请求" />
      ),
    },
    {
      key: "rejected",
      label: "已拒绝",
      children: filteredRequests.rejected.length > 0 ? (
        filteredRequests.rejected.map((request) => (
          <JoinRequestCard key={request.id} request={request} />
        ))
      ) : (
        <Empty description="没有已拒绝的加入请求" />
      ),
    },
    {
      key: "all",
      label: "全部",
      children: allRequests?.length > 0 ? (
        allRequests.map((request) => (
          <JoinRequestCard key={request.id} request={request} />
        ))
      ) : (
        <Empty description="没有加入请求" />
      ),
    },
  ];

  if (isLoading) {
    return <div style={{ padding: "24px" }}>Loading...</div>;
  }

  if (error) {
    return <div style={{ padding: "24px" }}>Error loading join requests</div>;
  }

  return (
    <div style={{ padding: "24px" }}>
      <Row gutter={[24, 24]} align="middle" style={{ marginBottom: 24 }}>
        <Col xs={24} sm={16}>
          <Title level={2}>加入请求管理</Title>
          <Text type="secondary">审核和管理家族谱的加入请求</Text>
        </Col>
        <Col xs={24} sm={8} style={{ textAlign: "right" }}>
          <Badge count={filteredRequests.pending.length} showZero offset={[10, 0]}>
            <BellOutlined style={{ fontSize: "24px" }} />
          </Badge>
        </Col>
      </Row>

      <Row gutter={[24, 24]}>
        <Col xs={24}>
          <Card>
            <Tabs
              activeKey={activeTab}
              onChange={setActiveTab}
              items={tabItems}
            />
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default JoinRequestsPage;
