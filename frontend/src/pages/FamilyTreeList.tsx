import React, { useState } from "react";
import { Card, Button, Space, Table, Tag, Input, Select, Modal, message } from "antd";
import { PlusOutlined, SearchOutlined, SettingOutlined, EditOutlined, DeleteOutlined, EyeOutlined } from "@ant-design/icons";
import { useFamilyTrees } from "@store/family_tree";
import { useNavigate } from "react-router-dom";

const FamilyTreeList: React.FC = () => {
  const navigate = useNavigate();
  const [searchText, setSearchText] = useState("");
  const [filterType, setFilterType] = useState<"all" | "private" | "public">("all");
  const [deleteModalOpen, setDeleteModalOpen] = useState(false);
  const [treeToDelete, setTreeToDelete] = useState<any>(null);

  const { data: familyTrees, isLoading } = useFamilyTrees();

  const handleCreate = () => {
    navigate("/family-trees/create");
  };

  const handleSearch = (value: string) => {
    setSearchText(value);
  };

  const handleFilterChange = (value: string) => {
    setFilterType(value as "all" | "private" | "public");
  };

  const handleEdit = (id: string) => {
    navigate(`/family-trees/${id}/settings`);
  };

  const handleView = (id: string) => {
    navigate(`/family-trees/${id}`);
  };

  const confirmDelete = () => {
    if (treeToDelete) {
      message.success(`族谱 "${treeToDelete.name}" 已删除`);
      setDeleteModalOpen(false);
      setTreeToDelete(null);
    }
  };

  const columns = [
    {
      title: "族谱名称",
      dataIndex: "name",
      key: "name",
      render: (text: string) => <strong>{text}</strong>,
    },
    {
      title: "家族姓氏",
      dataIndex: "familyName",
      key: "familyName",
    },
    {
      title: "成员数",
      dataIndex: "memberCount",
      key: "memberCount",
      render: (count: number) => <span>{count} 人</span>,
    },
    {
      title: "隐私级别",
      dataIndex: "privacyLevel",
      key: "privacyLevel",
      render: (level: string) => {
        const levelMap: Record<string, { text: string; color: string }> = {
          private: { text: "私密", color: "red" },
          family_only: { text: "仅家族", color: "orange" },
          public: { text: "公开", color: "green" },
        };
        const config = levelMap[level] || levelMap.private;
        return <Tag color={config.color}>{config.text}</Tag>;
      },
    },
    {
      title: "创建时间",
      dataIndex: "createdAt",
      key: "createdAt",
      render: (date: string) => new Date(date).toLocaleDateString("zh-CN"),
    },
    {
      title: "操作",
      key: "actions",
      render: (_, record: any) => (
        <Space size="small">
          <Button type="link" icon={<EyeOutlined />} onClick={() => handleView(record.id)}>
            查看
          </Button>
          <Button type="link" icon={<EditOutlined />} onClick={() => handleEdit(record.id)}>
            编辑
          </Button>
          <Button
            type="link"
            danger
            icon={<DeleteOutlined />}
            onClick={() => {
              setTreeToDelete(record);
              setDeleteModalOpen(true);
            }}
          >
            删除
          </Button>
        </Space>
      ),
    },
  ];

  // Filter trees based on search and privacy
  const filteredData = (familyTrees ?? []).filter((tree: any) => {
    const matchSearch = !searchText || tree.name.toLowerCase().includes(searchText.toLowerCase());
    const matchFilter = filterType === "all" || tree.privacyLevel === filterType;
    return matchSearch && matchFilter;
  });

  return (
    <div style={{ padding: "24px", maxWidth: "1200px", margin: "0 auto" }}>
      <Card
        title={
          <Space>
            <span>我的族谱</span>
            <Button type="primary" icon={<PlusOutlined />} onClick={handleCreate}>
              创建族谱
            </Button>
          </Space>
        }
        extra={
          <Space>
            <Input
              placeholder="搜索族谱"
              prefix={<SearchOutlined />}
              style={{ width: 200 }}
              value={searchText}
              onChange={(e) => handleSearch(e.target.value)}
              allowClear
            />
            <Select
              defaultValue="all"
              style={{ width: 120 }}
              onChange={handleFilterChange}
            >
              <Select.Option value="all">全部</Select.Option>
              <Select.Option value="private">私密</Select.Option>
              <Select.Option value="public">公开</Select.Option>
            </Select>
            <Button icon={<SettingOutlined />}>
              设置
            </Button>
          </Space>
        }
      >
        <Table
          columns={columns}
          dataSource={filteredData}
          rowKey="id"
          loading={isLoading}
          pagination={{
            total: filteredData.length,
            pageSize: 10,
            showSizeChanger: true,
            showTotal: (total, range) =>
              `第 ${range[0] + 1}-${range[1]} 页，共 ${total} 条`,
          }}
        />
      </Card>

      <Modal
        open={deleteModalOpen}
        title="确认删除"
        onOk={confirmDelete}
        onCancel={() => setDeleteModalOpen(false)}
        okText="删除"
        cancelText="取消"
        okType="danger"
      >
        <p>确定要删除族谱 <strong>{treeToDelete?.name}</strong> 吗？</p>
        <p style={{ color: "#999", fontSize: "14px" }}>
          此操作将删除该族谱及其所有成员和关系，且无法恢复。
        </p>
      </Modal>
    </div>
  );
};

export default FamilyTreeList;
