import React from "react";
import { List, Card, Button, Space, Input, InputNumber, Select, Empty, Tag, Avatar } from "antd";
import { SearchOutlined, FilterOutlined, PlusOutlined } from "@ant-design/icons";

interface MemberListProps {
  familyTreeId: string;
  members: any[];
  onAddMember?: () => void;
  onEditMember?: (member: any) => void;
  onDeleteMember?: (memberId: string) => void;
  onAddRelationship?: (member: any) => void;
}

const MemberList: React.FC<MemberListProps> = ({
  familyTreeId,
  members,
  onAddMember,
  onEditMember,
  onDeleteMember,
  onAddRelationship,
}) => {
  const [searchText, setSearchText] = React.useState("");
  const [filterGender, setFilterGender] = React.useState<string>("all");
  const [filterGeneration, setFilterGeneration] = React.useState<number | null>(null);

  // Filter members based on search and filters
  const filteredMembers = members.filter((member: any) => {
    const matchSearch =
      !searchText ||
      member.name.toLowerCase().includes(searchText.toLowerCase()) ||
      member.nickname?.toLowerCase().includes(searchText.toLowerCase());

    const matchGender = filterGender === "all" || member.gender === filterGender;

    const matchGeneration =
      !filterGeneration || member.generation === filterGeneration;

    return matchSearch && matchGender && matchGeneration;
  });

  const getGenderColor = (gender: string) => {
    return gender === "male" ? "blue" : "pink";
  };

  const getGenerationColor = (generation: number) => {
    const colors = ["#1890ff", "#52c41a", "#faad14", "#722ed1"];
    return colors[generation % colors.length];
  };

  return (
    <Card
      title={
        <Space>
          <span>成员列表</span>
          <Button type="primary" size="small" icon={<PlusOutlined />} onClick={onAddMember}>
            添加成员
          </Button>
        </Space>
      }
      extra={
        <Space>
          <Input
            placeholder="搜索成员"
            prefix={<SearchOutlined />}
            style={{ width: 200 }}
            value={searchText}
            onChange={(e) => setSearchText(e.target.value)}
            allowClear
          />
          <Select
            defaultValue="all"
            style={{ width: 100 }}
            onChange={(value) => setFilterGender(value)}
          >
            <Select.Option value="all">全部性别</Select.Option>
            <Select.Option value="male">男</Select.Option>
            <Select.Option value="female">女</Select.Option>
          </Select>
          <InputNumber
            placeholder="世代"
            style={{ width: 100 }}
            min={1}
            max={20}
            onChange={(value) => setFilterGeneration(value || null)}
            allowClear
          />
        </Space>
      }
    >
      {filteredMembers.length === 0 ? (
        <Empty
          description={
            <Space direction="vertical">
              <span>暂无成员</span>
              <Button type="primary" icon={<PlusOutlined />} onClick={onAddMember}>
                添加第一个成员
              </Button>
            </Space>
          }
        />
      ) : (
        <List
          grid={{ gutter: 16, xs: 1, sm: 2, md: 3, lg: 4, xl: 4, xxl: 6 }}
          dataSource={filteredMembers}
          renderItem={(member) => (
            <List.Item key={member.id}>
              <Card
                hoverable
                size="small"
                style={{
                  marginBottom: 16,
                  cursor: "pointer",
                }}
                bodyStyle={{ padding: "12px" }}
              >
                <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
                  <Avatar
                    size={48}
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
                      {member.nickname && (
                        <Tag color="geekblue" style={{ marginLeft: 8 }}>
                          {member.nickname}
                        </Tag>
                      )}
                    </div>

                    <Space size="small">
                      <Button type="link" size="small" onClick={() => onEditMember?.(member)}>
                        编辑
                      </Button>
                      <Button type="link" size="small" onClick={() => onAddRelationship?.(member)}>
                        添加关系
                      </Button>
                      <Button type="link" size="small" danger onClick={() => onDeleteMember?.(member.id)}>
                        删除
                      </Button>
                    </Space>
                  </div>

                  <div style={{ fontSize: "14px", color: "#666", marginTop: "8px" }}>
                    <div>
                      {member.gender && (
                        <Tag color={getGenderColor(member.gender)}>
                          {member.gender === "male" ? "男" : "女"}
                        </Tag>
                      )}
                      {member.generation && (
                        <Tag color={getGenerationColor(member.generation)}>
                          第 {member.generation} 代
                        </Tag>
                      )}
                    </div>
                    {member.birth_date && (
                      <div style={{ marginTop: "4px" }}>
                        {member.birth_date}
                      </div>
                    )}
                  </div>
                </div>
              </Card>
            </List.Item>
          )}
        />
      )}
    </Card>
  );
};

export default MemberList;
