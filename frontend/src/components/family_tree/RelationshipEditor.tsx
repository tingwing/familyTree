import React, { useState } from "react";
import { Modal, Form, Select, Input, Button, Space, Card, Tag, message } from "antd";
import { PlusOutlined, CloseOutlined } from "@ant-design/icons";
import { useUIStore } from "../../store/ui";

interface RelationshipEditorProps {
  visible: boolean;
  fromMember: any;
  toMember: any | null;
  onCancel: () => void;
  onSubmit: (values: any) => void;
  existingRelationships?: any[];
}

const RelationshipEditor: React.FC<RelationshipEditorProps> = ({
  visible,
  fromMember,
  toMember,
  onCancel,
  onSubmit,
  existingRelationships = [],
}) => {
  const [form] = Form.useForm();
  const setSelectedToMember = useUIStore((state) => state.setSelectedMemberId);

  const handleSubmit = async (values: any) => {
    try {
      await onSubmit(values);
      form.resetFields();
      setSelectedToMember(null);
      message.success("关系创建成功");
    } catch (error) {
      console.error("Relationship creation error:", error);
    }
  };

  const relationshipTypes = [
    { label: "父亲", value: "father" },
    { label: "母亲", value: "mother" },
    { label: "配偶", value: "spouse" },
    { label: "儿子", value: "child" },
    { label: "女儿", value: "child" },
    { label: "兄弟", value: "sibling" },
    { label: "姐妹", value: "sibling" },
  ];

  return (
    <Modal
      open={visible}
      title={
        <Space>
          <PlusOutlined />
          <span>添加关系</span>
          <span style={{ marginLeft: 8, color: "#666" }}>
            ({fromMember.name} → )
          </span>
        </Space>
      }
      onCancel={onCancel}
      footer={[
        <Button key="back" icon={<CloseOutlined />} onClick={onCancel}>
          取消
        </Button>,
        <Button key="submit" type="primary" onClick={() => form.submit()} htmlType="submit">
          添加关系
        </Button>,
      ]}
      width={600}
    >
      <Card
        title="选择关系类型和目标成员"
        style={{ marginBottom: 16 }}
      >
        <Form form={form} layout="vertical" onFinish={handleSubmit}>
          <Form.Item
            label="关系类型"
            name="relationshipType"
            rules={[{ required: true, message: "请选择关系类型" }]}
          >
            <Select placeholder="请选择关系类型">
              {relationshipTypes.map((type) => (
                <Select.Option key={type.value} value={type.value}>
                  {type.label}
                </Select.Option>
              ))}
            </Select>
          </Form.Item>

          <Form.Item
            label="目标成员姓名"
            name="targetMemberName"
            rules={[{ required: true, message: "请输入目标成员姓名" }]}
          >
            <Input placeholder="请输入目标成员姓名" />
          </Form.Item>

          <Form.Item
            label="目标成员"
            name="targetMember"
          >
            <Select
              showSearch
              placeholder="选择目标成员"
              filterOption={(input, option) =>
                option.label.toLowerCase().includes(input.toLowerCase())
              }
            >
              {toMember ? (
                <Select.Option key={toMember.id} value={toMember.id}>
                  {toMember.name}
                </Select.Option>
              ) : null}
            </Select>
          </Form.Item>

          <Form.Item label="详细说明">
            <Input.TextArea
              name="relationshipDetails"
              placeholder="输入详细说明（可选）"
              rows={3}
              maxLength={500}
            />
          </Form.Item>
        </Form>

        {existingRelationships && existingRelationships.length > 0 && (
          <Card
            title="现有关系"
            size="small"
          >
            <div style={{ marginBottom: 8 }}>
              <strong>此成员已存在关系：</strong>
            </div>
            <Space wrap>
              {existingRelationships.slice(0, 5).map((rel: any, index) => (
                <Tag key={index} closable color="blue">
                  {rel.relationship_type}
                </Tag>
              ))}
              {existingRelationships.length > 5 && (
                <Tag>{`+${existingRelationships.length - 5} 更多`}</Tag>
              )}
            </Space>
          </Card>
        )}
      </Card>
    </Modal>
  );
};

export default RelationshipEditor;
