import React, { useState } from "react";
import {
  Row,
  Col,
  Card,
  Typography,
  Input,
  Select,
  Button,
  Space,
  Tag,
  Empty,
  Pagination,
} from "antd";
import {
  SearchOutlined,
  FamilyOutlined,
  EnvironmentOutlined,
} from "@ant-design/icons";
import { useNavigate } from "react-router-dom";

import { useFamilyTrees } from "../store/family_tree";
import FamilyTreeCard from "../components/family_tree/FamilyTreeCard";
import { useCreateJoinRequest } from "../store/join_request";

const { Title, Text } = Typography;
const { Search } = Input;
const { Option } = Select;

const FamilyTreeSearch: React.FC = () => {
  const navigate = useNavigate();

  const [searchQuery, setSearchQuery] = useState("");
  const [familyName, setFamilyName] = useState<string | undefined>();
  const [privacyLevel, setPrivacyLevel] = useState<string | undefined>();
  const [page, setPage] = useState(1);
  const [pageSize] = useState(12);

  const { data: familyTrees, isLoading, error } = useFamilyTrees();
  const createJoinRequestMutation = useCreateJoinRequest();

  const handleSearch = (value: string) => {
    setSearchQuery(value);
  };

  const handleSearchClear = () => {
    setSearchQuery("");
  };

  const handlePageChange = (newPage: number) => {
    setPage(newPage);
  };

  const handleJoin = (familyTreeId: string) => {
    navigate(`/family-trees/${familyTreeId}/join`);
  };

  const filteredFamilyTrees = React.useMemo(() => {
    if (!familyTrees) return [];

    return familyTrees.filter((tree) => {
      let matches = true;

      // Filter by search query
      if (searchQuery) {
        const query = searchQuery.toLowerCase();
        matches =
          matches &&
          (tree.name.toLowerCase().includes(query) ||
           tree.familyName.toLowerCase().includes(query) ||
           tree.description?.toLowerCase().includes(query));
      }

      // Filter by family name
      if (familyName) {
        matches = matches && tree.familyName === familyName;
      }

      // Filter by privacy level
      if (privacyLevel) {
        matches = matches && tree.privacyLevel === privacyLevel;
      }

      return matches;
    });
  }, [familyTrees, searchQuery, familyName, privacyLevel]);

  // Paginate
  const paginatedTrees = filteredFamilyTrees.slice(
    (page - 1) * pageSize,
    page * pageSize
  );

  return (
    <div style={{ padding: "24px" }}>
      <Row gutter={[24, 24]} align="middle" style={{ marginBottom: 24 }}>
        <Col xs={24} sm={16}>
          <Title level={2}>搜索族谱</Title>
          <Text type="secondary">查找并加入已有的族谱</Text>
        </Col>
        <Col xs={24} sm={8} style={{ textAlign: "right" }}>
          <Button onClick={() => navigate("/my-family-trees")}>
            查看我的族谱
          </Button>
        </Col>
      </Row>

      <Card style={{ marginBottom: 24 }}>
        <Row gutter={[16, 16]}>
          <Col xs={24} sm={12} md={6}>
            <Search
              placeholder="搜索族谱名称或姓氏"
              allowClear
              onSearch={handleSearch}
              onChange={(e) => setSearchQuery(e.target.value)}
              onClear={handleSearchClear}
              prefix={<SearchOutlined />}
              size="large"
              value={searchQuery}
            />
          </Col>
          <Col xs={12} sm={6} md={4}>
            <Select
              placeholder="姓氏"
              allowClear
              style={{ width: "100%" }}
              onChange={setFamilyName}
              value={familyName}
            >
              <Option value="张">张</Option>
              <Option value="李">李</Option>
              <Option value="王">王</Option>
              <Option value="刘">刘</Option>
              <Option value="陈">陈</Option>
              <Option value="杨">杨</Option>
              <Option value="赵">赵</Option>
              <Option value="黄">黄</Option>
              <Option value="周">周</Option>
              <Option value="吴">吴</Option>
            </Select>
          </Col>
          <Col xs={12} sm={6} md={4}>
            <Select
              placeholder="可见性"
              allowClear
              style={{ width: "100%" }}
              onChange={setPrivacyLevel}
              value={privacyLevel}
            >
              <Option value="public">公开</Option>
              <Option value="private">私有</Option>
              <Option value="restricted">受限</Option>
            </Select>
          </Col>
        </Row>
      </Card>

      {isLoading ? (
        <div style={{ textAlign: "center", padding: "40px" }}>
          加载中...
        </div>
      ) : error ? (
        <div style={{ textAlign: "center", padding: "40px" }}>
          <Text type="danger">加载失败</Text>
        </div>
      ) : paginatedTrees.length > 0 ? (
        <>
          <Row gutter={[24, 24]}>
            {paginatedTrees.map((tree) => (
              <Col xs={24} sm={12} md={8} key={tree.id}>
                <FamilyTreeCard
                  familyTree={tree}
                  onJoin={() => handleJoin(tree.id)}
                />
              </Col>
            ))}
          </Row>
          <div style={{ textAlign: "center", marginTop: 24 }}>
            <Pagination
              current={page}
              total={filteredFamilyTrees.length}
              pageSize={pageSize}
              onChange={handlePageChange}
              showSizeChanger={false}
              showTotal={(total) => `共 ${total} 个族谱`}
            />
          </div>
        </>
      ) : (
        <Card>
          <Empty
            description="没有找到匹配的族谱"
            image={Empty.PRESENTED_IMAGE_SIMPLE}
          >
            <Button type="primary" onClick={() => navigate("/family-trees/create")}>
              创建族谱
            </Button>
          </Empty>
        </Card>
      )}
    </div>
  );
};

export default FamilyTreeSearch;
