import React from "react";
import { Form, Input, Select, DatePicker, InputNumber, Button, Space, Card, Modal } from "antd";
import { EditOutlined } from "@ant-design/icons";
import dayjs from "dayjs";

interface EditMemberFormProps {
  visible: boolean;
  member: any;
  onSubmit: (values: any) => void;
  onCancel: () => void;
  loading?: boolean;
}

const EditMemberForm: React.FC<EditMemberFormProps> = ({ visible, member, onSubmit, onCancel, loading }) => {
  const [form] = Form.useForm();

  const handleSubmit = async (values: any) => {
    try {
      await onSubmit(values);
      form.resetFields();
    } catch (error) {
      console.error("Form submission error:", error);
    }
  };

  // Initialize form with member data
  React.useEffect(() => {
    if (visible && member) {
      form.setFieldsValue({
        name: member.name,
        lastName: member.lastName,
        gender: member.gender,
        birthDate: member.birthDate ? dayjs(member.birthDate) : null,
        generation: member.generation,
        nickname: member.nickname,
      });
    }
  }, [visible, member, form]);

  return (
    <Modal
      open={visible}
      title={
        <Space>
          <EditOutlined />
          <span>编辑成员</span>
        </Space>
      }
      onCancel={onCancel}
      footer={[
        <Button key="back" onClick={onCancel}>
          取消
        </Button>,
        <Button key="submit" type="primary" onClick={() => form.submit()} loading={loading}>
          保存
        </Button>,
      ]}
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
          <Input placeholder="请输入姓氏" />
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

        <Form.Item label="世代">
          <InputNumber min={1} max={20} placeholder="输入世代" />
        </Form.Item>

        <Form.Item
          label="昵称"
          name="nickname"
        >
          <Input placeholder="输入昵称（可选）" />
        </Form.Item>
      </Form>
    </Modal>
  );
};

export default EditMemberForm;
