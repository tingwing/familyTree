import React from "react";
import { Form, Input, Button, Space, Typography } from "antd";
import { useMutation } from "@tanstack/react-query";

import { useCreateJoinRequest } from "../../store/join_request";
import type { CreateJoinRequestInput } from "../../services/join_requests";

const { TextArea } = Input;
const { Title, Text } = Typography;

interface JoinRequestFormProps {
  familyTreeId: string;
  familyTreeName: string;
  onSuccess?: () => void;
  onCancel?: () => void;
}

const JoinRequestForm: React.FC<JoinRequestFormProps> = ({
  familyTreeId,
  familyTreeName,
  onSuccess,
  onCancel,
}) => {
  const [form] = Form.useForm();

  const createJoinRequestMutation = useCreateJoinRequest();

  const handleSubmit = (values: any) => {
    const data: CreateJoinRequestInput = {
      familyTreeId,
      relationshipInfo: values.relationshipInfo,
      message: values.message,
    };

    createJoinRequestMutation.mutate(data, {
      onSuccess: () => {
        form.resetFields();
        onSuccess?.();
      },
    });
  };

  return (
    <div style={{ padding: "24px" }}>
      <Title level={3} style={{ marginBottom: 16 }}>
        加入 "{familyTreeName}"
      </Title>
      <Text type="secondary" style={{ display: "block", marginBottom: 24 }}>
        请填写您与该家族的关系信息，以便管理员审核您的加入申请
      </Text>

      <Form
        form={form}
        layout="vertical"
        onFinish={handleSubmit}
        autoComplete="off"
      >
        <Form.Item
          label="与家族的关系"
          name="relationshipInfo"
          rules={[
            { required: true, message: "请填写您与家族的关系" },
            { max: 500, message: "关系信息最多500个字符" },
          ]}
        >
          <TextArea
            rows={3}
            placeholder="例如：我是张三的儿子，祖籍河南省..."
            maxLength={500}
            showCount
          />
        </Form.Item>

        <Form.Item
          label="备注信息（可选）"
          name="message"
          rules={[{ max: 1000, message: "备注最多1000个字符" }]}
        >
          <TextArea
            rows={4}
            placeholder="您可以提供更多详细信息帮助管理员审核..."
            maxLength={1000}
            showCount
          />
        </Form.Item>

        <Form.Item>
          <Space>
            <Button
              type="primary"
              htmlType="submit"
              loading={createJoinRequestMutation.isPending}
            >
              提交申请
            </Button>
            <Button onClick={onCancel}>
              取消
            </Button>
          </Space>
        </Form.Item>
      </Form>

      {createJoinRequestMutation.isSuccess && (
        <div style={{ marginTop: 16, padding: "12px", background: "#f6ffed", border: "1px solid #b7eb8f", borderRadius: "4px" }}>
          <Text type="success">
            加入申请已提交，管理员审核后会通知您。
          </Text>
        </div>
      )}

      {createJoinRequestMutation.isError && (
        <div style={{ marginTop: 16, padding: "12px", background: "#fff1f0", border: "1px solid #ffa39e", borderRadius: "4px" }}>
          <Text type="danger">
            提交申请失败，请稍后重试。
          </Text>
        </div>
      )}
    </div>
  );
};

export default JoinRequestForm;
