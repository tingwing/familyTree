import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Button, Form, Input, message, Select, Card } from "antd";
import { PlusOutlined } from "@ant-design/icons";

export default function CreateFamilyTree() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [antForm] = Form.useForm();

  const handleSubmit = async (values: any) => {
    try {
      setLoading(true);
      // TODO: Call API to create family tree
      message.success("族谱创建成功！");
      navigate("/family-trees");
    } catch (error) {
      message.error("创建族谱失败，请稍后重试");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ maxWidth: 600, margin: "40px auto", padding: "0 16px" }}>
      <Card
        title={
          <span><PlusOutlined style={{ marginRight: 8 }} />创建新族谱</span>
        }
      >
        <Form
          form={antForm}
          layout="vertical"
          onFinish={handleSubmit}
          initialValues={{ privacy_level: "private" }}
        >
          <Form.Item
            label="族谱名称"
            name="name"
            rules={[
              { required: true, message: "请输入族谱名称" },
              { max: 255, message: "名称最多255个字符" },
            ]}
          >
            <Input placeholder="例如：张氏族谱" />
          </Form.Item>

          <Form.Item
            label="家族姓氏"
            name="family_name"
            rules={[
              { required: true, message: "请输入家族姓氏" },
              { max: 100, message: "姓氏最多100个字符" },
            ]}
          >
            <Input placeholder="例如：张" />
          </Form.Item>

          <Form.Item
            label="族谱描述"
            name="description"
            rules={[{ max: 1000, message: "描述最多1000个字符" }]}
          >
            <Input.TextArea rows={4} placeholder="简要描述这个族谱..." />
          </Form.Item>

          <Form.Item
            label="隐私设置"
            name="privacy_level"
            rules={[{ required: true, message: "请选择隐私设置" }]}
          >
            <Select
              options={[
                { label: "私有 - 仅自己可见", value: "private" },
                { label: "家族可见 - 家族成员可见", value: "family_only" },
                { label: "公开 - 所有人可见", value: "public" },
              ]}
            />
          </Form.Item>

          <Form.Item>
            <div style={{ display: "flex", gap: 16, justifyContent: "flex-end" }}>
              <Button onClick={() => navigate("/family-trees")}>取消</Button>
              <Button type="primary" htmlType="submit" loading={loading} icon={<PlusOutlined />}>
                创建族谱
              </Button>
            </div>
          </Form.Item>
        </Form>
      </Card>
    </div>
  );
}
