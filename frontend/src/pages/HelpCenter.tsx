import { useState } from "react";
import { Card, Input, Collapse, Button, message, Typography } from "antd";
import { SearchOutlined, QuestionCircleOutlined, BookOutlined, CustomerServiceOutlined } from "@ant-design/icons";

const { Panel } = Collapse;
const { Title, Paragraph, Text } = Typography;

interface FAQItem {
  question: string;
  answer: string;
}

const faqs: FAQItem[] = [
  {
    question: "如何创建新的族谱？",
    answer: "登录后点击"创建族谱"按钮，填写族谱名称、家族姓氏等信息即可创建。",
  },
  {
    question: "如何添加家庭成员？",
    answer: "在族谱详情页面点击"添加成员"按钮，填写成员信息并设置与其他成员的关系。",
  },
  {
    question: "如何导出族谱为PDF？",
    answer: "在族谱详情页面点击"导出PDF"按钮，选择导出格式和质量，等待导出完成后即可下载。",
  },
  {
    question: "如何邀请其他人加入我的族谱？",
    answer: "在族谱设置中开启"允许加入请求"，其他人可以申请加入，您可以在加入请求页面审核。",
  },
  {
    question: "忘记密码怎么办？",
    answer: "点击登录页面的"忘记密码"链接，输入注册邮箱即可重置密码。",
  },
  {
    question: "族谱支持哪些可视化格式？",
    answer: "支持层级图、径向图、竖排和横排4种可视化格式，您可以根据需要切换查看。",
  },
  {
    question: "如何修改个人信息？",
    answer: "点击右上角用户头像，选择"用户设置"，可以修改姓名、密码等个人信息。",
  },
];

export default function HelpCenter() {
  const [searchQuery, setSearchQuery] = useState("");
  const [filteredFaqs, setFilteredFaqs] = useState<FAQItem[]>(faqs);

  const handleSearch = (value: string) => {
    setSearchQuery(value);

    if (value.trim() === "") {
      setFilteredFaqs(faqs);
    } else {
      const filtered = faqs.filter((faq) =>
        faq.question.toLowerCase().includes(value.toLowerCase()) ||
        faq.answer.toLowerCase().includes(value.toLowerCase())
      );
      setFilteredFaqs(filtered);
    }
  };

  const handleContactSupport = () => {
    // TODO: Implement contact support functionality
    message.info("客服功能即将上线，请发送邮件至support@familytree.com");
  };

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-4xl mx-auto">
        <Title level={2} className="text-center mb-8">
          帮助中心
        </Title>

        {/* 搜索框 */}
        <div className="mb-8">
          <Input
            placeholder="搜索问题..."
            prefix={<SearchOutlined />}
            size="large"
            value={searchQuery}
            onChange={(e) => handleSearch(e.target.value)}
          />
        </div>

        {/* 快捷入口 */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
          <Card
            hoverable
            className="text-center"
            onClick={() => window.open('/docs/quickstart', '_blank')}
          >
            <BookOutlined className="text-4xl mb-2 text-blue-500" />
            <h3 className="text-lg font-medium mb-1">快速开始</h3>
            <p className="text-gray-600 text-sm">了解如何快速上手使用</p>
          </Card>

          <Card
            hoverable
            className="text-center"
            onClick={() => window.open('/docs/api', '_blank')}
          >
            <QuestionCircleOutlined className="text-4xl mb-2 text-green-500" />
            <h3 className="text-lg font-medium mb-1">常见问题</h3>
            <p className="text-gray-600 text-sm">查看更多FAQ解答</p>
          </Card>

          <Card
            hoverable
            className="text-center"
            onClick={handleContactSupport}
          >
            <CustomerServiceOutlined className="text-4xl mb-2 text-orange-500" />
            <h3 className="text-lg font-medium mb-1">联系客服</h3>
            <p className="text-gray-600 text-sm">获取人工帮助支持</p>
          </Card>
        </div>

        {/* FAQ列表 */}
        <Card title={<div className="flex items-center gap-2"><QuestionCircleOutlined /><span>常见问题</span></div>}>
          <Collapse accordion>
            {filteredFaqs.map((faq, index) => (
              <Panel header={faq.question} key={index}>
                <Paragraph className="mb-0">
                  {faq.answer}
                </Paragraph>
              </Panel>
            ))}
          </Collapse>

          {filteredFaqs.length === 0 && (
            <div className="text-center py-8 text-gray-500">
              <p>未找到相关问题</p>
              <Button type="link" onClick={() => setSearchQuery("")}>
                清除搜索条件
              </Button>
            </div>
          )}
        </Card>

        {/* 其他帮助资源 */}
        <div className="mt-8">
          <Title level={4} className="mb-4">其他资源</Title>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Card title="文档中心">
              <ul className="space-y-2">
                <li>
                  <Button type="link" href="/docs/quickstart" target="_blank">
                    快速开始指南
                  </Button>
                </li>
                <li>
                  <Button type="link" href="/docs/api" target="_blank">
                    API文档
                  </Button>
                </li>
                <li>
                  <Button type="link" href="/docs/privacy" target="_blank">
                    隐私政策
                  </Button>
                </li>
                <li>
                  <Button type="link" href="/docs/terms" target="_blank">
                    服务条款
                  </Button>
                </li>
              </ul>
            </Card>

            <Card title="联系我们">
              <div className="space-y-3">
                <div>
                  <Text strong>邮箱:</Text>
                  <Text> support@familytree.com</Text>
                </div>
                <div>
                  <Text strong>工作时间:</Text>
                  <Text> 周一至周五 9:00-18:00</Text>
                </div>
                <div>
                  <Text strong>响应时间:</Text>
                  <Text> 通常在24小时内回复</Text>
                </div>
                <Button type="primary" block onClick={handleContactSupport}>
                  联系客服
                </Button>
              </div>
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
}
