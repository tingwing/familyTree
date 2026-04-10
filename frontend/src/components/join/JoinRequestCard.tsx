import React from "react";
import { Card, Typography, Tag, Space, Button, Row, Col } from "antd";
import {
  CheckCircleOutlined,
  CloseCircleOutlined,
  ClockCircleOutlined,
  StopOutlined,
} from "@ant-design/icons";
import { useMutation } from "@tanstack/react-query";

import {
  useApproveJoinRequest,
  useRejectJoinRequest,
  useCancelJoinRequest,
} from "../../store/join_request";
import ApproveRejectButtons from "./ApproveRejectButtons";

const { Text, Paragraph } = Typography;

interface JoinRequestCardProps {
  request: {
    id: string;
    familyTreeId: string;
    userId: string;
    relationshipInfo: string;
    message?: string;
    status: string;
    approvedBy?: string;
    approvedAt?: string;
    rejectionReason?: string;
    createdAt: string;
  };
}

const JoinRequestCard: React.FC<JoinRequestCardProps> = ({ request }) => {
  const approveMutation = useApproveJoinRequest();
  const rejectMutation = useRejectJoinRequest();
  const cancelMutation = useCancelJoinRequest();

  const getStatusIcon = (status: string) => {
    switch (status) {
      case "pending":
        return <ClockCircleOutlined style={{ color: "#faad14", fontSize: "24px" }} />;
      case "approved":
        return <CheckCircleOutlined style={{ color: "#52c41a", fontSize: "24px" }} />;
      case "rejected":
        return <CloseCircleOutlined style={{ color: "#ff4d4f", fontSize: "24px" }} />;
      case "cancelled":
        return <StopOutlined style={{ color: "#999", fontSize: "24px" }} />;
      default:
        return <ClockCircleOutlined />;
    }
  };

  const getStatusLabel = (status: string) => {
    const labels: Record<string, string> = {
      pending: "待审核",
      approved: "已批准",
      rejected: "已拒绝",
      cancelled: "已取消",
    };
    return labels[status] || status;
  };

  const getStatusColor = (status: string) => {
    const colors: Record<string, string> = {
      pending: "orange",
      approved: "green",
      rejected: "red",
      cancelled: "default",
    };
    return colors[status] || "default";
  };

  const handleApprove = () => {
    approveMutation.mutate({
      requestId: request.id,
      data: { role: "viewer" },
    });
  };

  const handleReject = () => {
    rejectMutation.mutate({
      requestId: request.id,
      data: { rejectionReason: "" },
    });
  };

  const handleCancel = () => {
    cancelMutation.mutate(request.id);
  };

  const isPending = request.status === "pending";
  const isOwnRequest = request.userId === "current-user-id"; // TODO: Get current user ID

  return (
    <Card
      style={{ marginBottom: 16 }}
      title={
        <Space>
          {getStatusIcon(request.status)}
          <Text strong>加入请求 #{request.id.slice(-8)}</Text>
          <Tag color={getStatusColor(request.status)}>
            {getStatusLabel(request.status)}
          </Tag>
        </Space>
      }
    >
      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12}>
          <Text type="secondary">申请者：</Text>
          <Text strong> 用户-{request.userId.slice(-8)}</Text>
        </Col>
        <Col xs={24} sm={12}>
          <Text type="secondary">申请时间：</Text>
          <Text>{new Date(request.createdAt).toLocaleString()}</Text>
        </Col>
      </Row>

      <div style={{ marginTop: 16 }}>
        <Text type="secondary">与家族的关系：</Text>
        <Paragraph style={{ marginTop: 8, marginBottom: 0 }}>
          {request.relationshipInfo}
        </Paragraph>
      </div>

      {request.message && (
        <div style={{ marginTop: 16 }}>
          <Text type="secondary">备注信息：</Text>
          <Paragraph style={{ marginTop: 8, marginBottom: 0 }}>
            {request.message}
          </Paragraph>
        </div>
      )}

      {request.status === "approved" && (
        <div style={{ marginTop: 16 }}>
          <Text type="secondary">审批人：</Text>
          <Text> {request.approvedBy}</Text>
          <br />
          <Text type="secondary">审批时间：</Text>
          <Text>
            {request.approvedAt
              ? new Date(request.approvedAt).toLocaleString()
              : "-"}
          </Text>
        </div>
      )}

      {request.status === "rejected" && request.rejectionReason && (
        <div style={{ marginTop: 16 }}>
          <Text type="secondary" strong>拒绝原因：</Text>
          <Paragraph style={{ marginTop: 8, marginBottom: 0, color: "#ff4d4f" }}>
            {request.rejectionReason}
          </Paragraph>
        </div>
      )}

      {isPending && (
        <div style={{ marginTop: 24, borderTop: "1px solid #f0f0f0", paddingTop: 16 }}>
          {isOwnRequest ? (
            <Button
              danger
              block
              onClick={handleCancel}
              loading={cancelMutation.isPending}
            >
              取消申请
            </Button>
          ) : (
            <ApproveRejectButtons
              onApprove={handleApprove}
              onReject={handleReject}
              loading={approveMutation.isPending || rejectMutation.isPending}
            />
          )}
        </div>
      )}
    </Card>
  );
};

export default JoinRequestCard;
