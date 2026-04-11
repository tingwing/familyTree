import React, { useState } from "react";
import { Button, Space, Modal, Form, Input, message } from "antd";
import { CheckCircleOutlined, CloseCircleOutlined } from "@ant-design/icons";

const { TextArea } = Input;

interface ApproveRejectButtonsProps {
  onApprove: (role?: string) => void;
  onReject: (reason?: string) => void;
  loading?: boolean;
}

const ApproveRejectButtons: React.FC<ApproveRejectButtonsProps> = ({
  onApprove,
  onReject,
  loading = false,
}) => {
  const [approveModalVisible, setApproveModalVisible] = useState(false);
  const [rejectModalVisible, setRejectModalVisible] = useState(false);
  const [rejectReason, setRejectReason] = useState("");
  const [approveRole, setApproveRole] = useState("viewer");

  const handleApproveClick = () => {
    setApproveModalVisible(true);
  };

  const handleRejectClick = () => {
    setRejectModalVisible(true);
  };

  const handleApproveConfirm = () => {
    setApproveModalVisible(false);
    onApprove(approveRole);
    setApproveRole("viewer");
  };

  const handleRejectConfirm = () => {
    if (!rejectReason.trim()) {
      message.warning("请填写拒绝原因");
      return;
    }
    setRejectModalVisible(false);
    const reason = rejectReason;
    setRejectReason("");
    onReject(reason);
  };

  const handleModalCancel = () => {
    setApproveModalVisible(false);
    setRejectModalVisible(false);
    setRejectReason("");
    setApproveRole("viewer");
  };

  return (
    <>
      <Space style={{ width: "100%", justifyContent: "center" }}>
        <Button
          type="primary"
          icon={<CheckCircleOutlined />}
          onClick={handleApproveClick}
          loading={loading}
          style={{ minWidth: 120 }}
        >
          批准
        </Button>
        <Button
          danger
          icon={<CloseCircleOutlined />}
          onClick={handleRejectClick}
          loading={loading}
          style={{ minWidth: 120 }}
        >
          拒绝
        </Button>
      </Space>

      <Modal
        title="批准加入请求"
        open={approveModalVisible}
        onOk={handleApproveConfirm}
        onCancel={handleModalCancel}
        okText="确认批准"
        cancelText="取消"
      >
        <Form layout="vertical">
          <Form.Item label="分配角色">
            <select
              value={approveRole}
              onChange={(e) => setApproveRole(e.target.value)}
              style={{ width: "100%" }}
            >
              <option value="viewer">查看者</option>
              <option value="editor">编辑者</option>
              <option value="admin">管理员</option>
            </select>
          </Form.Item>
          <div style={{ padding: "12px", background: "#e6f7ff", borderRadius: "4px" }}>
            <p style={{ marginBottom: 0 }}>
              <strong>查看者：</strong>只能查看族谱内容，无法编辑
            </p>
            <p style={{ marginBottom: 0 }}>
              <strong>编辑者：</strong>可以添加和编辑成员，无法删除
            </p>
            <p style={{ marginBottom: 0 }}>
              <strong>管理员：</strong>拥有除删除族谱外的所有权限
            </p>
          </div>
        </Form>
      </Modal>

      <Modal
        title="拒绝加入请求"
        open={rejectModalVisible}
        onOk={handleRejectConfirm}
        onCancel={handleModalCancel}
        okText="确认拒绝"
        cancelText="取消"
        okButtonProps={{ danger: true }}
      >
        <Form layout="vertical">
          <Form.Item
            label="拒绝原因"
            required
            rules={[{ required: true, message: "请填写拒绝原因" }]}
          >
            <TextArea
              rows={4}
              placeholder="请说明拒绝此加入请求的原因..."
              value={rejectReason}
              onChange={(e) => setRejectReason(e.target.value)}
              maxLength={500}
              showCount
            />
          </Form.Item>
        </Form>
      </Modal>
    </>
  );
};

export default ApproveRejectButtons;
