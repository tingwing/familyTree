import { useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { Card, Form, Input, Button, message, Tabs, Select, Switch, Space } from "antd";
import { SettingOutlined, ArrowLeftOutlined } from "@ant-design/icons";

interface FamilyTreeSettingsForm {
  name: string;
  description?: string;
  privacy_level: string;
  allow_search: boolean;
  allow_join_requests: boolean;
}

export default function FamilyTreeSettings() {
  const { id: familyTreeId } = useParams();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [activeTab, setActiveTab] = useState("basic");

  const [familyTree, setFamilyTree] = useState<any>(null);
  const [form] = useState<FamilyTreeSettingsForm>({
    name: "",
    description: "",
    privacy_level: "private",
    allow_search: false,
    allow_join_requests: true,
  });

  useEffect(() => {
    loadFamilyTreeDetails();
  }, [familyTreeId]);

  const loadFamilyTreeDetails = async () => {
    try {
      setLoading(true);
      // TODO: Call API to get family tree details
      // const response = await familyTreeService.getFamilyTree(familyTreeId);
      // setFamilyTree(response);
      // setForm({
      //   name: response.name,
      //   description: response.description,
      //   privacy_level: response.privacy_level,
      //   allow_search: response.allow_search,
      //   allow_join_requests: response.allow_join_requests,
      // });
    } catch (error) {
      message.error("加载族谱信息失败");
      console.error("Load family tree error:", error);
    } finally {
      setLoading(false);
    }
  };

  const handleSaveSettings = async () => {
    try {
      setSaving(true);
      // TODO: Call API to update family tree settings
      // await familyTreeService.updateFamilyTree(familyTreeId, form);
      message.success("设置保存成功！");
    } catch (error) {
      message.error("保存设置失败，请稍后重试");
      console.error("Save settings error:", error);
    } finally {
      setSaving(false);
    }
  };

  const handleDeleteFamilyTree = async () => {
    if (!window.confirm("确定要删除这个族谱吗？此操作不可恢复。")) {
      return;
    }

    try {
      setSaving(true);
      // TODO: Call API to delete family tree
      // await familyTreeService.deleteFamilyTree(familyTreeId);
      message.success("族谱已删除");
      navigate("/family-trees");
    } catch (error) {
      message.error("删除族谱失败");
      console.error("Delete family tree error:", error);
    } finally {
      setSaving(false);
    }
  };

  const basicSettingsTab = (
    <Form layout="vertical" initialValues={form}>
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
          placeholder="族谱名称"
          value={form.name}
          onChange={(e) => setForm({ ...form, name: e.target.value })}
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
    </Form>
  );

  const privacySettingsTab = (
    <Form layout="vertical" initialValues={form}>
      <Form.Item
        label="隐私级别"
        name="privacy_level"
        rules={[{ required: true, message: "请选择隐私级别" }]}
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

      <Form.Item
        label="允许搜索"
        name="allow_search"
        valuePropName="checked"
      >
        <Switch
          checked={form.allow_search}
          onChange={(checked) => setForm({ ...form, allow_search: checked })}
          checkedChildren="是"
          unCheckedChildren="否"
        />
        <p className="text-sm text-gray-500 mt-1">
          开启后，其他用户可以在搜索中发现此族谱
        </p>
      </Form.Item>

      <Form.Item
        label="允许加入请求"
        name="allow_join_requests"
        valuePropName="checked"
      >
        <Switch
          checked={form.allow_join_requests}
          onChange={(checked) => setForm({ ...form, allow_join_requests: checked })}
          checkedChildren="是"
          unCheckedChildren="否"
        />
        <p className="text-sm text-gray-500 mt-1">
          开启后，用户可以申请加入此族谱，需要管理员审核
        </p>
      </Form.Item>
    </Form>
  );

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <span>加载中...</span>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-3xl mx-auto">
        <Card
          title={
            <div className="flex items-center gap-2">
              <SettingOutlined />
              <span>族谱设置</span>
            </div>
          }
          extra={
            <Button
              type="text"
              icon={<ArrowLeftOutlined />}
              onClick={() => navigate(`/family-trees/${familyTreeId}`)}
            >
              返回
            </Button>
          }
        >
          {familyTree && (
            <div className="mb-4 p-4 bg-gray-50 rounded">
              <p className="font-medium">
                {familyTree.name} ({familyTree.family_name})
              </p>
              <p className="text-sm text-gray-600">
                成员数量: {familyTree.member_count} | 创建时间: {new Date(familyTree.created_at).toLocaleDateString()}
              </p>
            </div>
          )}

          <Tabs
            activeKey={activeTab}
            onChange={setActiveTab}
            items={[
              {
                key: "basic",
                label: "基本设置",
                children: basicSettingsTab,
              },
              {
                key: "privacy",
                label: "隐私设置",
                children: privacySettingsTab,
              },
            ]}
          />

          <div className="mt-6 border-t pt-4">
            <div className="flex gap-4 justify-between">
              <Button
                danger
                onClick={handleDeleteFamilyTree}
                loading={saving}
              >
                删除族谱
              </Button>
              <div className="flex gap-4">
                <Button onClick={() => navigate(`/family-trees/${familyTreeId}`)}>
                  取消
                </Button>
                <Button
                  type="primary"
                  onClick={handleSaveSettings}
                  loading={saving}
                >
                  保存设置
                </Button>
              </div>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
}
