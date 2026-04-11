import React, { useState } from "react";
import {
  Layout,
  Button,
  Space,
  Typography,
  Tabs,
  Dropdown,
  Modal,
  message,
} from "antd";
import {
  ArrowLeftOutlined,
  DownloadOutlined,
  SettingOutlined,
  PlusOutlined,
  EllipsisOutlined,
  DeleteOutlined,
} from "@ant-design/icons";
import { useNavigate, useParams } from "react-router-dom";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import type { MenuProps } from "antd";

import { getFamilyTree, deleteFamilyTree } from "../services/family_trees";
import { familyTreeKeys } from "../store/family_tree";
import apiClient from "../services/api";
import FamilyTreeView from "../components/family_tree/FamilyTreeView";
import MemberList from "../components/family_tree/MemberList";
import FamilyHistory from "../components/family_tree/FamilyHistory";
import ExportPDF from "../components/family_tree/ExportPDF";
import AddMemberForm from "../components/family_tree/AddMemberForm";
import MemberCard from "../components/family_tree/MemberCard";

const { Header, Content, Sider } = Layout;
const { Title, Text } = Typography;

const FamilyTreeDetail: React.FC = () => {
  const navigate = useNavigate();
  const { id: familyTreeId } = useParams<{ id: string }>();
  const [activeTab, setActiveTab] = useState("tree");
  const [exportModalVisible, setExportModalVisible] = useState(false);
  const [addMemberModalVisible, setAddMemberModalVisible] = useState(false);
  const [selectedMemberId, setSelectedMemberId] = useState<string | null>(null);

  const queryClient = useQueryClient();

  const { data: familyTree, isLoading, error } = useQuery({
    queryKey: ["family-tree", familyTreeId],
    queryFn: () => getFamilyTree(familyTreeId!),
    enabled: !!familyTreeId,
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => deleteFamilyTree(id),
    onSuccess: () => {
      message.success("族谱删除成功");
      queryClient.invalidateQueries({ queryKey: familyTreeKeys.all });
      navigate("/family-trees");
    },
    onError: (error: any) => {
      message.error(error.response?.data?.detail || "删除失败");
    },
  });

  const handleBack = () => {
    navigate("/family-trees");
  };

  const handleExport = () => {
    setExportModalVisible(true);
  };

  const handleAddMember = () => {
    setAddMemberModalVisible(true);
  };

  const handleDeleteFamilyTree = () => {
    Modal.confirm({
      title: "确认删除",
      content: `确定要删除"${familyTree?.name}"吗？此操作不可恢复。`,
      okText: "确认",
      cancelText: "取消",
      okButtonProps: { danger: true },
      onOk: () => {
        if (familyTreeId) {
          deleteMutation.mutate(familyTreeId);
        }
      },
    });
  };

  const moreMenuItems: MenuProps["items"] = [
    {
      key: "settings",
      label: "族谱设置",
      icon: <SettingOutlined />,
      onClick: () => navigate(`/family-trees/${familyTreeId}/settings`),
    },
    {
      type: "divider",
    },
    {
      key: "delete",
      label: "删除族谱",
      icon: <DeleteOutlined />,
      danger: true,
      onClick: handleDeleteFamilyTree,
    },
  ];

  const tabItems = [
    {
      key: "tree",
      label: "家族树",
      children: <FamilyTreeView familyTreeId={familyTreeId!} />,
    },
    {
      key: "members",
      label: "成员列表",
      children: <MemberList members={[]} familyTreeId={familyTreeId!} />,
    },
    {
      key: "history",
      label: "家族历史",
      children: <FamilyHistory events={[]} familyTreeId={familyTreeId!} />,
    },
  ];

  if (isLoading) {
    return <div>Loading...</div>;
  }

  if (error) {
    return <div>Error loading family tree</div>;
  }

  return (
    <Layout style={{ minHeight: "100vh" }}>
      <Header
        style={{
          background: "#fff",
          padding: "0 24px",
          borderBottom: "1px solid #f0f0f0",
        }}
      >
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
          }}
        >
          <Space>
            <Button
              type="text"
              icon={<ArrowLeftOutlined />}
              onClick={handleBack}
            >
              返回
            </Button>
            <Title level={3} style={{ margin: 0 }}>
              {familyTree?.name}
            </Title>
            <Text type="secondary">{familyTree?.familyName}氏</Text>
          </Space>
          <Space>
            <Button
              type="primary"
              icon={<PlusOutlined />}
              onClick={handleAddMember}
            >
              添加成员
            </Button>
            <Button icon={<DownloadOutlined />} onClick={handleExport}>
              导出
            </Button>
            <Dropdown menu={{ items: moreMenuItems }} placement="bottomRight">
              <Button icon={<EllipsisOutlined />} />
            </Dropdown>
          </Space>
        </div>
      </Header>

      <Layout>
        <Content style={{ padding: "24px" }}>
          <Tabs
            activeKey={activeTab}
            onChange={setActiveTab}
            items={tabItems}
          />
        </Content>

        <Sider
          width={300}
          style={{
            background: "#fff",
            borderLeft: "1px solid #f0f0f0",
            overflow: "auto",
          }}
        >
          {selectedMemberId ? (
            <div style={{ padding: "16px" }}>
              <MemberCard
                member={{ id: selectedMemberId } as any}
              />
            </div>
          ) : (
            <div
              style={{
                padding: "16px",
                textAlign: "center",
                color: "#999",
              }}
            >
              点击成员查看详情
            </div>
          )}
        </Sider>
      </Layout>

      <ExportPDF
        visible={exportModalVisible}
        onClose={() => setExportModalVisible(false)}
        familyTreeId={familyTreeId!}
      />

      {addMemberModalVisible && (
        <AddMemberForm
          onSubmit={async (values) => {
            try {
              const birthDate = values.birthDate
                ? values.birthDate.format("YYYY-MM-DD")
                : undefined;
              await apiClient.post(`/api/v1/members/?family_tree_id=${familyTreeId}`, {
                name: values.name,
                first_name: values.name.split(/\s+/).slice(1).join(" ") || values.name,
                last_name: values.lastName || values.name.charAt(0),
                gender: values.gender,
                birth_date: birthDate,
                generation: values.generation,
                nickname: values.nickname,
              });
              message.success("成员添加成功！");
              setAddMemberModalVisible(false);
              queryClient.invalidateQueries({ queryKey: ["visualization"] });
            } catch (error: any) {
              message.error(error.message || "添加成员失败");
            }
          }}
          onCancel={() => setAddMemberModalVisible(false)}
        />
      )}
    </Layout>
  );
};

export default FamilyTreeDetail;
