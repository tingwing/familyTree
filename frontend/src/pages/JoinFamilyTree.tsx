import { useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { Card, Form, Input, Button, message, Select } from "antd";
import { UserOutlined, TeamOutlined } from "@ant-design/icons";

interface JoinFamilyTreeForm {
  relationship_info: string;
  message?: string;
}

export default function JoinFamilyTree() {
  const { id: familyTreeId } = useParams();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [familyTree, setFamilyTree] = useState<any>(null);
  const [hasPendingRequest, setHasPendingRequest] = useState(false);

  const [form] = useState<JoinFamilyTreeForm>({
    relationship_info: "",
    message: "",
  });

  useEffect(() => {
    loadFamilyTreeInfo();
    checkPendingRequest();
  }, [familyTreeId]);

  const loadFamilyTreeInfo = async () => {
    try {
      setLoading(true);
      // TODO: Call API to get family tree info
      // const response = await familyTreeService.getFamilyTree(familyTreeId);
      // setFamilyTree(response);
    } catch (error) {
      message.error("加载族谱信息失败");
      console.error("Load family tree error:", error);
    } finally {
      setLoading(false);
    }
  };

  const checkPendingRequest = async () => {
    try {
      // TODO: Check if user already has a pending join request
      // const pending = await joinRequestService.checkPendingRequest(familyTreeId);
      // setHasPendingRequest(pending);
    } catch (error) {
      console.error("Check pending request error:", error);
    }
  };

  const handleSubmit = async () => {
    try {
      setSubmitting(true);
      // TODO: Call API to submit join request
      // await joinRequestService.createJoinRequest({
      //   family_tree_id: familyTreeId,
      //   relationship_info: form.relationship_info,
      //   message: form.message,
      // });
      message.success("加入申请已提交，请等待管理员审核");
      navigate("/join-requests");
    } catch (error) {
      message.error("提交加入申请失败");
      console.error("Submit join request error:", error);
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <span>加载中...</span>
      </div>
    );
  }

  if (hasPendingRequest) {
    return (
      <div className="container mx-auto px-4 py-8">
        <div className="max-w-xl mx-auto">
          <Card>
            <div className="text-center py-8">
              <TeamOutlined className="text-6xl mb-4 text-yellow-500" />
              <h2 className="text-2xl font-medium mb-4">您已有待审核的加入申请</h2>
              <p className="text-gray-600 mb-6">
                您已经提交了加入此族谱的申请，请耐心等待管理员审核。
              </p>
              <div className="space-x-4">
                <Button onClick={() => navigate("/join-requests")}>
                  查看我的申请
                </Button>
                <Button type="primary" onClick={() => navigate(`/family-trees/${familyTreeId}`)}>
                  返回族谱详情
                </Button>
              </div>
            </div>
          </Card>
        </div>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-xl mx-auto">
        <Card
          title={
            <div className="flex items-center gap-2">
              <TeamOutlined />
              <span>申请加入族谱</span>
            </div>
          }
        >
          {familyTree && (
            <div className="mb-6 p-4 bg-blue-50 rounded">
              <h3 className="text-xl font-medium mb-2">{familyTree.name}</h3>
              <p className="text-gray-600">
                家族姓氏：{familyTree.family_name} | 成员数量：{familyTree.member_count}
              </p>
              <p className="text-sm text-gray-500">
                创建时间：{new Date(familyTree.created_at).toLocaleDateString()}
              </p>
            </div>
          )}

          <Form layout="vertical" initialValues={form}>
            <Form.Item
              label="与家族的关系"
              name="relationship_info"
              rules={[
                { required: true, message: "请说明您与此家族的关系" },
                { min: 1, message: "关系描述至少1个字符" },
                { max: 500, message: "关系描述最多500个字符" },
              ]}
              extra="例如：我是张三的儿子，我的母亲是李四"
            >
              <Input.TextArea
                rows={3}
                placeholder="请说明您与此家族的关系，如父子、母子、夫妻、兄弟姐妹等"
                value={form.relationship_info}
                onChange={(e) => setForm({ ...form, relationship_info: e.target.value })}
              />
            </Form.Item>

            <Form.Item
              label="申请说明"
              name="message"
              rules={[
                { max: 1000, message: "申请说明最多1000个字符" },
              ]}
              extra="可选，您可以提供更多关于您的信息或加入原因"
            >
              <Input.TextArea
                rows={4}
                placeholder="可选：提供更多关于您的信息..."
                value={form.message}
                onChange={(e) => setForm({ ...form, message: e.target.value })}
              />
            </Form.Item>

            <div className="bg-yellow-50 p-4 rounded mb-4">
              <div className="flex items-start gap-2">
                <UserOutlined className="text-yellow-500 mt-1" />
                <div>
                  <p className="font-medium mb-1">注意事项：</p>
                  <ul className="list-disc pl-6 space-y-1 text-sm">
                    <li>请确保关系信息真实准确</li>
                    <li>管理员可能会要求提供证明材料</li>
                    <li>虚假信息可能导致申请被拒绝</li>
                    <li>提交后请耐心等待审核结果</li>
                  </ul>
                </div>
              </div>
            </div>

            <Form.Item>
              <div className="flex gap-4 justify-end">
                <Button onClick={() => navigate(`/family-trees/${familyTreeId}`)}>
                  取消
                </Button>
                <Button
                  type="primary"
                  onClick={handleSubmit}
                  loading={submitting}
                  icon={<TeamOutlined />}
                >
                  提交申请
                </Button>
              </div>
            </Form.Item>
          </Form>
        </Card>
      </div>
    </div>
  );
}
