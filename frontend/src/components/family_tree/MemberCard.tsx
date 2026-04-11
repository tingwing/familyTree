import React from "react";
import { Card, Avatar, Button, Space, Tag, Dropdown, Modal } from "antd";
import { UserOutlined, EditOutlined, DeleteOutlined, MoreOutlined, ManOutlined, WomanOutlined, PlusOutlined } from "@ant-design/icons";
import type { MenuProps } from "antd";

interface MemberCardProps {
  member: any;
  onEdit?: (member: any) => void;
  onDelete?: (memberId: string) => void;
  onAddRelationship?: (member: any) => void;
}

const MemberCard: React.FC<MemberCardProps> = ({
  member,
  onEdit,
  onDelete,
  onAddRelationship,
}) => {
  const [deleteModalOpen, setDeleteModalOpen] = React.useState(false);

  const getGenderIcon = (gender: string) => {
    return gender === "male" ? <ManOutlined /> : <WomanOutlined />;
  };

  const getGenerationColor = (generation: number) => {
    const colors = ["#1890ff", "#52c41a", "#faad14", "#f5222d", "#722ed1"];
    return colors[generation % colors.length];
  };

  const menuItems: MenuProps["items"] = [
    {
      key: "edit",
      label: "编辑",
      icon: <EditOutlined />,
      onClick: () => onEdit?.(member),
    },
    {
      key: "add-relationship",
      label: "添加关系",
      icon: <PlusOutlined />,
      onClick: () => onAddRelationship?.(member),
    },
    {
      key: "delete",
      label: "删除",
      icon: <DeleteOutlined />,
      danger: true,
      onClick: () => setDeleteModalOpen(true),
    },
  ];

  const handleDelete = () => {
    if (onDelete) {
      onDelete(member.id);
    }
    setDeleteModalOpen(false);
  };

  return (
    <>
      <Card
        hoverable
        style={{ marginBottom: 16 }}
        bodyStyle={{ padding: "16px" }}
      >
        <div style={{ display: "flex", alignItems: "flex-start", gap: 12 }}>
          <Avatar
            size={64}
            icon={getGenderIcon(member.gender || "male")}
            style={{
              backgroundColor: getGenerationColor(member.generation || 1),
            }}
          >
            {member.name ? member.name.charAt(0) : "??"}
          </Avatar>

          <div style={{ flex: 1 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <h3 style={{ margin: 0, fontSize: "16px" }}>
                {member.name}
              </h3>

              <Dropdown menu={{ items: menuItems }} trigger={["click"]}>
                <Button icon={<MoreOutlined />} type="text" size="small" />
              </Dropdown>
            </div>

            <div style={{ fontSize: "14px", color: "#666", marginTop: "4px" }}>
              {member.nickname && <Tag color="blue">{member.nickname}</Tag>}
              {member.gender && (
                <Tag color={member.gender === "male" ? "cyan" : "pink"}>
                  {member.gender === "male" ? "男" : "女"}
                </Tag>
              )}
              {member.generation && (
                <Tag color="geekblue">第 {member.generation} 代</Tag>
              )}
            </div>

            {member.birth_date && (
              <div style={{ fontSize: "12px", color: "#999", marginTop: "8px" }}>
                {member.birth_date}
              </div>
            )}
          </div>
        </div>

        {member.bio && (
          <div style={{ marginTop: 12, fontSize: "14px", color: "#666" }}>
            {member.bio}
          </div>
        )}
      </Card>

      <Modal
        open={deleteModalOpen}
        title="确认删除"
        onOk={handleDelete}
        onCancel={() => setDeleteModalOpen(false)}
        okText="删除"
        cancelText="取消"
        okType="danger"
      >
        <p>确定要删除成员 <strong>{member.name}</strong> 吗？</p>
        <p style={{ color: "#999", fontSize: "12px" }}>
          此操作将删除该成员及其所有关系，但不会删除其他成员。
        </p>
      </Modal>
    </>
  );
};

export default MemberCard;
