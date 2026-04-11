import React, { useState } from "react";
import { Form, Input, Select, DatePicker, InputNumber, Button, Space, Card } from "antd";
import { PlusOutlined } from "@ant-design/icons";
import type { Dayjs } from "dayjs";
import dayjs from "dayjs";

interface AddMemberFormProps {
  onSubmit: (values: any) => void;
  loading?: boolean;
  onCancel?: () => void;
}

const AddMemberForm: React.FC<AddMemberFormProps> = ({ onSubmit, loading, onCancel }) => {
  const [form] = Form.useForm();

  const handleSubmit = async (values: any) => {
    try {
      await onSubmit(values);
      form.resetFields();
    } catch (error) {
      console.error("Form submission error:", error);
    }
  };

  return (
    <Card
      title={
        <Space>
          <PlusOutlined />
          <span>添加成员</span>
        </Space>
      }
      style={{ marginBottom: 20 }}
    >
      <Form
        form={form}
        layout="vertical"
        onFinish={handleSubmit}
      >
        <Form.Item
          label="姓名"
          name="name"
          rules={[{ required: true, message: "请输入姓名" }]}
        >
          <Input placeholder="请输入姓名" />
        </Form.Item>

        <Form.Item
          label="姓"
          name="lastName"
          rules={[{ required: true, message: "请输入姓氏" }]}
        >
          <Input placeholder="请输入姓氏（如：张）" />
        </Form.Item>

        <Form.Item
          label="性别"
          name="gender"
          rules={[{ required: true, message: "请选择性别" }]}
        >
          <Select placeholder="请选择性别">
            <Select.Option value="male">男</Select.Option>
            <Select.Option value="female">女</Select.Option>
            <Select.Option value="other">其他</Select.Option>
          </Select>
        </Form.Item>

        <Form.Item
          label="出生日期"
          name="birthDate"
          rules={[{ required: true, message: "请选择出生日期" }]}
        >
          <DatePicker style={{ width: "100%" }} />
        </Form.Item>

        <Form.Item label="世代" name="generation">
          <InputNumber min={1} max={20} placeholder="输入世代" />
        </Form.Item>

        <Form.Item
          label="昵称"
          name="nickname"
        >
          <Input placeholder="输入昵称（可选）" />
        </Form.Item>

        <Form.Item>
          <Space>
            <Button type="primary" htmlType="submit" loading={loading} icon={<PlusOutlined />}>
              添加成员
            </Button>
            {onCancel && (
              <Button onClick={onCancel}>
                取消
              </Button>
            )}
          </Space>
        </Form.Item>
      </Form>
    </Card>
  );
};

export default AddMemberForm;
