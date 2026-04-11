import { useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { Card, Form, Input, Button, message, Tabs, Select, Switch, Spin } from "antd";
import { SettingOutlined, ArrowLeftOutlined } from "@ant-design/icons";
import apiClient from "../services/api";

export default function FamilyTreeSettings() {
  const { id: familyTreeId } = useParams();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [activeTab, setActiveTab] = useState("basic");
  const [antForm] = Form.useForm();

  useEffect(() => {
    if (familyTreeId) loadFamilyTreeDetails();
  }, [familyTreeId]);

  const loadFamilyTreeDetails = async () => {
    try {
      setLoading(true);
      const response = await apiClient.get(`/api/v1/family-trees/${familyTreeId}`);
      const tree = response.data;
      antForm.setFieldsValue({
        name: tree.name,
        description: tree.description,
        privacy_level: tree.privacy_level || "private",
        allow_search: tree.allow_search ?? false,
        allow_join_requests: tree.allow_join_requests ?? true,
      });
    } catch (error) {
      message.error("加载族谱信息失败");
    } finally {
      setLoading(false);
    }
  };

  const handleSaveSettings = async (values: any) => {
    try {
      setSaving(true);
      await apiClient.put(`/api/v1/family-trees/${familyTreeId}`, {
        name: values.name,
        description: values.description,
        privacy_level: values.privacy_level,
      });
      message.success("设置保存成功！");
    } catch (error: any) {
      message.error(error.message || "保存设置失败，请稍后重试");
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
      await apiClient.delete(`/api/v1/family-trees/${familyTreeId}`);
      message.success("族谱已删除");
      navigate("/family-trees");
    } catch (error: any) {
      message.error(error.message || "删除族谱失败");
    } finally {
      setSaving(false);
    }
  };

  const basicSettingsTab = (
    <>
      <Form.Item
        label="族谱名称"
        name="name"
        rules={[
          { required: true, message: "请输入族谱名称" },
          { max: 255, message: "名称最多255个字符" },
        ]}
      >
        <Input placeholder="族谱名称" />
      </Form.Item>
      <Form.Item
        label="族谱描述"
        name="description"
        rules={[{ max: 1000, message: "描述最多1000个字符" }]}
      >
        <Input.TextArea rows={4} placeholder="简要描述这个族谱..." />
      </Form.Item>
    </>
  );

  const privacySettingsTab = (
    <>
      <Form.Item
        label="隐私级别"
        name="privacy_level"
        rules={[{ required: true, message: "请选择隐私级别" }]}
      >
        <Select
          options={[
            { label: "私有 - 仅自己可见", value: "private" },
            { label: "家族可见 - 家族成员可见", value: "family_only" },
            { label: "公开 - 所有人可见", value: "public" },
          ]}
        />
      </Form.Item>
      <Form.Item label="允许搜索" name="allow_search" valuePropName="checked">
        <Switch checkedChildren="是" unCheckedChildren="否" />
      </Form.Item>
      <Form.Item label="允许加入请求" name="allow_join_requests" valuePropName="checked">
        <Switch checkedChildren="是" unCheckedChildren="否" />
      </Form.Item>
    </>
  );

  if (loading) {
    return (
      <div style={{ display: "flex", justifyContent: "center", alignItems: "center", minHeight: "50vh" }}>
        <Spin size="large" />
      </div>
    );
  }

  return (
    <div style={{ maxWidth: 800, margin: "40px auto", padding: "0 16px" }}>
      <Card
        title={<span><SettingOutlined style={{ marginRight: 8 }} />族谱设置</span>}
        extra={
          <Button type="text" icon={<ArrowLeftOutlined />} onClick={() => navigate(`/family-trees/${familyTreeId}`)}>
            返回
          </Button>
        }
      >
        <Form
          form={antForm}
          layout="vertical"
          onFinish={handleSaveSettings}
          onFinishFailed={() => {
            if (activeTab !== "basic") {
              setActiveTab("basic");
              message.warning("请先填写基本设置中的必填项");
            }
          }}
        >
          <Tabs
            activeKey={activeTab}
            onChange={setActiveTab}
            items={[
              { key: "basic", label: "基本设置", children: basicSettingsTab, forceRender: true },
              { key: "privacy", label: "隐私设置", children: privacySettingsTab, forceRender: true },
            ]}
          />

          <div style={{ marginTop: 24, borderTop: "1px solid #f0f0f0", paddingTop: 16, display: "flex", justifyContent: "space-between" }}>
            <Button danger onClick={handleDeleteFamilyTree} loading={saving}>
              删除族谱
            </Button>
            <div style={{ display: "flex", gap: 16 }}>
              <Button onClick={() => navigate(`/family-trees/${familyTreeId}`)}>取消</Button>
              <Button type="primary" htmlType="submit" loading={saving}>保存设置</Button>
            </div>
          </div>
        </Form>
      </Card>
    </div>
  );
}
