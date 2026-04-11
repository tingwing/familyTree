import React from "react";
import { Form, Input, Button, Card, Typography, Checkbox } from "antd";
import { UserOutlined, LockOutlined, MailOutlined } from "@ant-design/icons";
import { useNavigate, Link } from "react-router-dom";
import { useMutation } from "@tanstack/react-query";
import { register as registerApi } from "../services/auth";

const { Title, Text } = Typography;

interface RegisterFormData {
  username: string;
  email: string;
  password: string;
  confirmPassword: string;
  first_name: string;
  last_name: string;
  agree: boolean;
}

const Register: React.FC = () => {
  const navigate = useNavigate();
  const [form] = Form.useForm();

  const registerMutation = useMutation({
    mutationFn: (data: Omit<RegisterFormData, "confirmPassword" | "agree">) =>
      registerApi(data),
    onSuccess: () => {
      // Show success message
      // TODO: Add proper notification system
      alert("注册成功！请登录");

      // Redirect to login page
      navigate("/login");
    },
    onError: (error: any) => {
      console.error("Registration failed:", error);
      const errorMessage = error.response?.data?.detail || "注册失败，请稍后重试";
      alert(errorMessage);
    },
  });

  const handleSubmit = (values: RegisterFormData) => {
    const { confirmPassword, agree, ...registerData } = values;
    registerMutation.mutate(registerData);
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
          maxWidth: 450,
          boxShadow: "0 10px 40px rgba(0,0,0,0.1)",
        }}
      >
        <div style={{ textAlign: "center", marginBottom: 24 }}>
          <Title level={2} style={{ marginBottom: 8 }}>
            创建账号
          </Title>
          <Text type="secondary">加入家族谱系统</Text>
        </div>

        <Form
          form={form}
          name="register"
          onFinish={handleSubmit}
          layout="vertical"
          size="large"
          autoComplete="off"
        >
          <Form.Item
            label="姓"
            name="last_name"
            rules={[
              { required: true, message: "请输入姓" },
              { max: 50, message: "最多50个字符" },
            ]}
          >
            <Input prefix={<UserOutlined />} placeholder="例如：张" />
          </Form.Item>

          <Form.Item
            label="名"
            name="first_name"
            rules={[
              { required: true, message: "请输入名" },
              { max: 50, message: "最多50个字符" },
            ]}
          >
            <Input prefix={<UserOutlined />} placeholder="例如：三" />
          </Form.Item>

          <Form.Item
            label="用户名"
            name="username"
            rules={[
              { required: true, message: "请输入用户名" },
              { min: 3, message: "用户名至少3个字符" },
              { max: 50, message: "用户名最多50个字符" },
            ]}
          >
            <Input prefix={<UserOutlined />} placeholder="请输入用户名" />
          </Form.Item>

          <Form.Item
            label="邮箱"
            name="email"
            rules={[
              { required: true, message: "请输入邮箱" },
              { type: "email", message: "请输入有效的邮箱地址" },
            ]}
          >
            <Input prefix={<MailOutlined />} placeholder="请输入邮箱" />
          </Form.Item>

          <Form.Item
            label="密码"
            name="password"
            rules={[
              { required: true, message: "请输入密码" },
              { min: 8, message: "密码至少8个字符" },
              { max: 100, message: "密码最多100个字符" },
            ]}
          >
            <Input.Password
              prefix={<LockOutlined />}
              placeholder="请输入密码（至少8个字符）"
            />
          </Form.Item>

          <Form.Item
            label="确认密码"
            name="confirmPassword"
            dependencies={["password"]}
            rules={[
              { required: true, message: "请确认密码" },
              ({ getFieldValue }) => ({
                validator(_, value) {
                  if (!value || getFieldValue("password") === value) {
                    return Promise.resolve();
                  }
                  return Promise.reject(new Error("两次输入的密码不一致"));
                },
              }),
            ]}
          >
            <Input.Password
              prefix={<LockOutlined />}
              placeholder="请再次输入密码"
            />
          </Form.Item>

          <Form.Item
            name="agree"
            valuePropName="checked"
            rules={[
              {
                validator: (_, value) =>
                  value
                    ? Promise.resolve()
                    : Promise.reject(new Error("请同意服务条款")),
              },
            ]}
          >
            <Checkbox>
              我已阅读并同意 <Link to="/terms">服务条款</Link> 和{" "}
              <Link to="/privacy">隐私政策</Link>
            </Checkbox>
          </Form.Item>

          <Form.Item>
            <Button
              type="primary"
              htmlType="submit"
              loading={registerMutation.isPending}
              block
            >
              注册
            </Button>
          </Form.Item>
        </Form>

        <div style={{ textAlign: "center", marginTop: 16 }}>
          <Text>
            已有账号？{" "}
            <Link to="/login" style={{ fontWeight: 500 }}>
              立即登录
            </Link>
          </Text>
        </div>
      </Card>
    </div>
  );
};

export default Register;
