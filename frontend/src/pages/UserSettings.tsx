import { useState } from "react";
import { Card, Form, Input, Button, message, Tabs, Avatar, Divider } from "antd";
import { UserOutlined, MailOutlined, LockOutlined, SafetyOutlined } from "@ant-design/icons";

interface UserProfileForm {
  username: string;
  email: string;
  first_name: string;
  last_name: string;
}

interface ChangePasswordForm {
  old_password: string;
  new_password: string;
  confirm_password: string;
}

export default function UserSettings() {
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState("profile");
  const [savingProfile, setSavingProfile] = useState(false);
  const [changingPassword, setChangingPassword] = useState(false);

  const [user, setUser] = useState<any>(null);
  const [profileForm, setProfileForm] = useState<UserProfileForm>({
    username: "",
    email: "",
    first_name: "",
    last_name: "",
  });

  const [passwordForm, setPasswordForm] = useState<ChangePasswordForm>({
    old_password: "",
    new_password: "",
    confirm_password: "",
  });

  const handleUpdateProfile = async () => {
    try {
      setSavingProfile(true);
      // TODO: Call API to update user profile
      // await authService.updateProfile(profileForm);
      message.success("个人信息更新成功！");
    } catch (error) {
      message.error("更新个人信息失败");
      console.error("Update profile error:", error);
    } finally {
      setSavingProfile(false);
    }
  };

  const handleChangePassword = async () => {
    // Validate passwords
    if (passwordForm.new_password !== passwordForm.confirm_password) {
      message.error("新密码和确认密码不一致");
      return;
    }

    if (passwordForm.new_password.length < 8) {
      message.error("新密码至少8个字符");
      return;
    }

    try {
      setChangingPassword(true);
      // TODO: Call API to change password
      // await authService.changePassword({
      //   old_password: passwordForm.old_password,
      //   new_password: passwordForm.new_password,
      // });
      message.success("密码修改成功！请重新登录");
      setPasswordForm({
        old_password: "",
        new_password: "",
        confirm_password: "",
      });
    } catch (error) {
      message.error("密码修改失败");
      console.error("Change password error:", error);
    } finally {
      setChangingPassword(false);
    }
  };

  const profileSettingsTab = (
    <div>
      <div className="flex items-center gap-6 mb-6">
        <Avatar size={80} icon={<UserOutlined />} />
        <div>
          <h2 className="text-2xl font-medium">{user?.username || "用户"}</h2>
          <p className="text-gray-600">{user?.email || "user@example.com"}</p>
        </div>
      </div>

      <Divider />

      <Form layout="vertical" initialValues={profileForm}>
        <Form.Item
          label="用户名"
          name="username"
        >
          <Input
            disabled
            value={profileForm.username}
            prefix={<UserOutlined />}
          />
        </Form.Item>

        <Form.Item
          label="邮箱"
          name="email"
        >
          <Input
            disabled
            value={profileForm.email}
            prefix={<MailOutlined />}
          />
        </Form.Item>

        <Form.Item
          label="名"
          name="first_name"
          rules={[
            { required: true, message: "请输入名" },
          ]}
        >
          <Input
            value={profileForm.first_name}
            onChange={(e) => setProfileForm({ ...profileForm, first_name: e.target.value })}
          />
        </Form.Item>

        <Form.Item
          label="姓"
          name="last_name"
          rules={[
            { required: true, message: "请输入姓" },
          ]}
        >
          <Input
            value={profileForm.last_name}
            onChange={(e) => setProfileForm({ ...profileForm, last_name: e.target.value })}
          />
        </Form.Item>

        <Form.Item>
          <Button
            type="primary"
            onClick={handleUpdateProfile}
            loading={savingProfile}
            block
          >
            保存个人信息
          </Button>
        </Form.Item>
      </Form>
    </div>
  );

  const securitySettingsTab = (
    <div>
      <h3 className="text-xl font-medium mb-6">安全设置</h3>
      <Form layout="vertical">
        <Form.Item
          label="当前密码"
          name="old_password"
          rules={[
            { required: true, message: "请输入当前密码" },
          ]}
        >
          <Input.Password
            value={passwordForm.old_password}
            onChange={(e) => setPasswordForm({ ...passwordForm, old_password: e.target.value })}
            prefix={<LockOutlined />}
          />
        </Form.Item>

        <Form.Item
          label="新密码"
          name="new_password"
          rules={[
            { required: true, message: "请输入新密码" },
            { min: 8, message: "新密码至少8个字符" },
          ]}
        >
          <Input.Password
            value={passwordForm.new_password}
            onChange={(e) => setPasswordForm({ ...passwordForm, new_password: e.target.value })}
            prefix={<SafetyOutlined />}
          />
        </Form.Item>

        <Form.Item
          label="确认新密码"
          name="confirm_password"
          rules={[
            { required: true, message: "请确认新密码" },
            ({ getFieldValue }) => ({
              validator(_, value) {
                if (value && value !== getFieldValue('new_password')) {
                  return Promise.reject(new Error('两次输入的密码不一致'));
                }
                return Promise.resolve();
              },
            }),
          ]}
        >
          <Input.Password
            value={passwordForm.confirm_password}
            onChange={(e) => setPasswordForm({ ...passwordForm, confirm_password: e.target.value })}
            prefix={<SafetyOutlined />}
          />
        </Form.Item>

        <Form.Item>
          <Button
            type="primary"
            onClick={handleChangePassword}
            loading={changingPassword}
            block
          >
            修改密码
          </Button>
        </Form.Item>
      </Form>
    </div>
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
      <div className="max-w-2xl mx-auto">
        <Card title="用户设置">
          <Tabs
            activeKey={activeTab}
            onChange={setActiveTab}
            items={[
              {
                key: "profile",
                label: "个人信息",
                children: profileSettingsTab,
              },
              {
                key: "security",
                label: "安全设置",
                children: securitySettingsTab,
              },
            ]}
          />
        </Card>
      </div>
    </div>
  );
}
