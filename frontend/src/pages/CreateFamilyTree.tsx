import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Button, Form, Input, message, Select, Card } from "antd";
import { PlusOutlined } from "@ant-design/icons";

interface CreateFamilyTreeForm {
  name: string;
  family_name: string;
  description?: string;
  privacy_level: string;
}

export default function CreateFamilyTree() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [form] = useState<CreateFamilyTreeForm>({
    name: "",
    family_name: "",
    description: "",
    privacy_level: "private",
  });

  const handleSubmit = async () => {
    try {
      setLoading(true);
      // TODO: Call API to create family tree
      // const response = await familyTreeService.createFamilyTree(form);
      message.success("族谱创建成功！");
      navigate(`/family-trees/${response.id}`);
    } catch (error) {
      message.error("创建族谱失败，请稍后重试");
      console.error("Create family tree error:", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-2xl mx-auto">
        <Card
          title={
            <div className="flex items-center gap-2">
              <PlusOutlined />
              <span>创建新族谱</span>
            </div>
          }
        >
          <Form
            layout="vertical"
            onFinish={handleSubmit}
            initialValues={form}
          >
            <Form.Item
              label="族谱名称"
              name="name"
              rules={[
                { required: true, message: "请输入族谱名称" },
                { min: 1, message: "名称至少1个字符" },
                { max: 255, message: "名称最多255个字符" },
              ]}
            >
              <Input
                placeholder="例如：张氏族谱"
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
              />
            </Form.Item>

            <Form.Item
              label="家族姓氏"
              name="family_name"
              rules={[
                { required: true, message: "请输入家族姓氏" },
                { min: 1, message: "姓氏至少1个字符" },
                { max: 100, message: "姓氏最多100个字符" },
              ]}
            >
              <Input
                placeholder="例如：张"
                value={form.family_name}
                onChange={(e) => setForm({ ...form, family_name: e.target.value })}
              />
            </Form.Item>

            <Form.Item
              label="族谱描述"
              name="description"
              rules={[
                { max: 1000, message: "描述最多1000个字符" },
              ]}
            >
              <Input.TextArea
                rows={4}
                placeholder="简要描述这个族谱..."
                value={form.description}
                onChange={(e) => setForm({ ...form, description: e.target.value })}
              />
            </Form.Item>

            <Form.Item
              label="隐私设置"
              name="privacy_level"
              rules={[{ required: true, message: "请选择隐私设置" }]}
            >
              <Select
                value={form.privacy_level}
                onChange={(value) => setForm({ ...form, privacy_level: value })}
                options={[
                  { label: "私有 - 仅自己可见", value: "private" },
                  { label: "家族可见 - 家族成员可见", value: "family_only" },
                  { label: "公开 - 所有人可见", value: "public" },
                ]}
              />
            </Form.Item>

            <Form.Item>
              <div className="flex gap-4 justify-end">
                <Button onClick={() => navigate("/family-trees")}>
                  取消
                </Button>
                <Button
                  type="primary"
                  htmlType="submit"
                  loading={loading}
                  icon={<PlusOutlined />}
                >
                  创建族谱
                </Button>
              </div>
            </Form.Item>
          </Form>
        </Card>

        <div className="mt-6 text-center text-gray-500">
          <p className="text-sm">
            创建族谱后，您可以添加家庭成员、设置权限、导出族谱等
          </p>
        </div>
      </div>
    </div>
  );
}
