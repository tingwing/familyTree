import React from "react";
import { Form, Input, Button, Card, Typography, Divider } from "antd";
import { UserOutlined, LockOutlined, WechatOutlined } from "@ant-design/icons";
import { useNavigate, Link } from "react-router-dom";
import { useMutation } from "@tanstack/react-query";
import { login as loginApi } from "../services/auth";

const { Title, Text } = Typography;

interface LoginFormData {
  email: string;
  password: string;
}

const Login: React.FC = () => {
  const navigate = useNavigate();
  const [form] = Form.useForm();

  const loginMutation = useMutation({
    mutationFn: (data: LoginFormData) =>
      loginApi(data.email, data.password),
    onSuccess: (data) => {
      // Store tokens
      localStorage.setItem("access_token", data.access_token);
      localStorage.setItem("refresh_token", data.refresh_token);

      // Redirect to dashboard
      navigate("/dashboard");
    },
    onError: (error: any) => {
      console.error("Login failed:", error);
      form.setFields([
        {
          name: "password",
          errors: [error.response?.data?.detail || "登录失败，请检查邮箱和密码"],
        },
      ]);
    },
  });

  const handleWeChatLogin = () => {
    // TODO: Implement WeChat login
    console.log("WeChat login not implemented yet");
  };

  const handleSubmit = (values: LoginFormData) => {
    loginMutation.mutate(values);
  };

  return (
    <div
      style={{
        minHeight: "100vh",
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        background: "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
        padding: "20px",
      }}
    >
      <Card
        style={{
          width: "100%",
          maxWidth: 400,
          boxShadow: "0 10px 40px rgba(0,0,0,0.1)",
        }}
      >
        <div style={{ textAlign: "center", marginBottom: 24 }}>
          <Title level={2} style={{ marginBottom: 8 }}>
            欢迎回来
          </Title>
          <Text type="secondary">登录到家族谱系统</Text>
        </div>

        <Form
          form={form}
          name="login"
          onFinish={handleSubmit}
          layout="vertical"
          size="large"
          autoComplete="off"
        >
          <Form.Item
            label="邮箱"
            name="email"
            rules={[
              { required: true, message: "请输入邮箱" },
              { type: "email", message: "请输入有效的邮箱地址" },
            ]}
          >
            <Input
              prefix={<UserOutlined />}
              placeholder="请输入邮箱"
            />
          </Form.Item>

          <Form.Item
            label="密码"
            name="password"
            rules={[
              { required: true, message: "请输入密码" },
              { min: 6, message: "密码至少6个字符" },
            ]}
          >
            <Input.Password
              prefix={<LockOutlined />}
              placeholder="请输入密码"
            />
          </Form.Item>

          <Form.Item>
            <Button
              type="primary"
              htmlType="submit"
              loading={loginMutation.isPending}
              block
            >
              登录
            </Button>
          </Form.Item>

          <Divider>或</Divider>

          <Button
            icon={<WechatOutlined />}
            onClick={handleWeChatLogin}
            block
            style={{ marginBottom: 16 }}
          >
            微信登录
          </Button>
        </Form>

        <div style={{ textAlign: "center", marginTop: 16 }}>
          <Text>
            还没有账号？{" "}
            <Link to="/register" style={{ fontWeight: 500 }}>
              立即注册
            </Link>
          </Text>
        </div>
      </Card>
    </div>
  );
};

export default Login;
