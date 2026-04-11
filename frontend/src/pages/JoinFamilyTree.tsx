import { useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { Card, Form, Input, Button, message } from "antd";
import { TeamOutlined, UserOutlined } from "@ant-design/icons";

export default function JoinFamilyTree() {
  const { id: familyTreeId } = useParams();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [familyTree, setFamilyTree] = useState<any>(null);
  const [hasPendingRequest, setHasPendingRequest] = useState(false);
  const [antForm] = Form.useForm();

  useEffect(() => {
    loadFamilyTreeInfo();
  }, [familyTreeId]);

  const loadFamilyTreeInfo = async () => {
    try {
      setLoading(true);
      // TODO: Call API to get family tree info
    } catch (error) {
      message.error("加载族谱信息失败");
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (values: any) => {
    try {
      setSubmitting(true);
      // TODO: Call API to submit join request
      message.success("加入申请已提交，请等待管理员审核");
      navigate("/join-requests");
    } catch (error) {
      message.error("提交加入申请失败");
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div style={{ display: "flex", justifyContent: "center", alignItems: "center", minHeight: "100vh" }}>
        <span>加载中...</span>
      </div>
    );
  }

  if (hasPendingRequest) {
    return (
      <div style={{ maxWidth: 560, margin: "40px auto", padding: "0 16px" }}>
        <Card>
          <div style={{ textAlign: "center", padding: "32px 0" }}>
            <TeamOutlined style={{ fontSize: 48, marginBottom: 16, color: "#faad14" }} />
            <h2>您已有待审核的加入申请</h2>
            <p style={{ color: "#666", marginBottom: 24 }}>
              您已经提交了加入此族谱的申请，请耐心等待管理员审核。
            </p>
            <div style={{ display: "flex", gap: 16, justifyContent: "center" }}>
              <Button onClick={() => navigate("/join-requests")}>查看我的申请</Button>
              <Button type="primary" onClick={() => navigate(`/family-trees/${familyTreeId}`)}>返回族谱详情</Button>
            </div>
          </div>
        </Card>
      </div>
    );
  }

  return (
    <div style={{ maxWidth: 560, margin: "40px auto", padding: "0 16px" }}>
      <Card title={<span><TeamOutlined style={{ marginRight: 8 }} />申请加入族谱</span>}>
        {familyTree && (
          <div style={{ marginBottom: 24, padding: 16, background: "#e6f7ff", borderRadius: 8 }}>
            <h3 style={{ marginBottom: 8 }}>{familyTree.name}</h3>
            <p style={{ color: "#666" }}>
              家族姓氏：{familyTree.family_name} | 成员数量：{familyTree.member_count}
            </p>
          </div>
        )}

        <Form form={antForm} layout="vertical" onFinish={handleSubmit}>
          <Form.Item
            label="与家族的关系"
            name="relationship_info"
            rules={[
              { required: true, message: "请说明您与此家族的关系" },
              { max: 500, message: "关系描述最多500个字符" },
            ]}
            extra="例如：我是张三的儿子，我的母亲是李四"
          >
            <Input.TextArea rows={3} placeholder="请说明您与此家族的关系" />
          </Form.Item>

          <Form.Item
            label="申请说明"
            name="message"
            rules={[{ max: 1000, message: "申请说明最多1000个字符" }]}
            extra="可选，您可以提供更多关于您的信息或加入原因"
          >
            <Input.TextArea rows={4} placeholder="可选：提供更多关于您的信息..." />
          </Form.Item>

          <Card size="small" style={{ marginBottom: 24, background: "#fffbe6" }}>
            <p><UserOutlined /> <strong>注意事项：</strong></p>
            <ul style={{ paddingLeft: 20, marginTop: 8 }}>
              <li>请确保关系信息真实准确</li>
              <li>管理员可能会要求提供证明材料</li>
              <li>虚假信息可能导致申请被拒绝</li>
            </ul>
          </Card>

          <Form.Item>
            <div style={{ display: "flex", gap: 16, justifyContent: "flex-end" }}>
              <Button onClick={() => navigate(`/family-trees/${familyTreeId}`)}>取消</Button>
              <Button type="primary" htmlType="submit" loading={submitting} icon={<TeamOutlined />}>
                提交申请
              </Button>
            </div>
          </Form.Item>
        </Form>
      </Card>
    </div>
  );
}
