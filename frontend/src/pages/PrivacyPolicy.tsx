import { Card, Typography } from "antd";
import { SafetyOutlined } from "@ant-design/icons";

const { Title, Paragraph, Text } = Typography;

export default function PrivacyPolicy() {
  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-4xl mx-auto">
        <Card
          title={
            <div className="flex items-center gap-2">
              <SafetyOutlined />
              <span>隐私政策</span>
            </div>
          }
        >
          <div className="prose max-w-none">
            <Title level={2} className="mb-6">隐私政策</Title>

            <Paragraph className="text-gray-600 mb-6">
              多家族族谱 SaaS 平台（以下简称"我们"）重视用户隐私，本政策说明我们如何收集、使用、存储和保护您的个人信息。
            </Paragraph>

            <Title level={3} className="mb-4">1. 信息收集</Title>
            <Paragraph>
              <Text strong>1.1 我们收集的信息</Text><br />
              我们可能收集以下类型的信息：
            </Paragraph>
            <ul className="list-disc pl-6 mb-4 space-y-2">
              <li>
                <Text strong>账户信息：</Text>用户名、邮箱、密码（加密存储）、姓名等
              </li>
              <li>
                <Text strong>家族信息：</Text>家族名称、族谱内容、成员信息、关系数据等
              </li>
              <li>
                <Text strong>媒体文件：</Text>用户上传的照片、文档等文件
              </li>
              <li>
                <Text strong>日志信息：</Text>登录时间、操作记录、设备信息等
              </li>
              <li>
                <Text strong>技术信息：</Text>IP地址、浏览器类型、操作系统版本等
              </li>
            </ul>

            <Paragraph>
              <Text strong>1.2 信息收集方式</Text><br />
              我们通过以下方式收集信息：
            </Paragraph>
            <ul className="list-disc pl-6 mb-4 space-y-2">
              <li>用户主动提供的信息（如注册、填写表单）</li>
              <li>用户使用服务时自动收集的信息（如日志、操作记录）</li>
              <li>通过Cookie和类似技术收集的信息</li>
            </ul>

            <Title level={3} className="mb-4">2. 信息使用</Title>
            <Paragraph>我们使用收集的信息用于以下目的：</Paragraph>
            <ul className="list-disc pl-6 mb-4 space-y-2">
              <li>提供、维护和改进我们的服务</li>
              <li>验证用户身份和权限</li>
              <li>处理用户请求和交易</li>
              <li>发送服务通知和更新</li>
              <li>分析和改进服务性能</li>
              <li>防范欺诈和滥用行为</li>
              <li>遵守法律法规要求</li>
            </ul>

            <Title level={3} className="mb-4">3. 信息共享</Title>
            <Paragraph>
              <Text strong>3.1 我们不会出售您的个人信息</Text><br />
              我们承诺不会在未经您同意的情况下出售、出租或以其他方式交易您的个人信息。
            </Paragraph>

            <Paragraph>
              <Text strong>3.2 信息共享情形</Text><br />
              我们可能在以下情况下共享您的信息：
            </Paragraph>
            <ul className="list-disc pl-6 mb-4 space-y-2">
              <li>
                <Text strong>获得您的同意：</Text>在获得您明确同意的情况下共享特定信息
              </li>
              <li>
                <Text strong>法律要求：</Text>根据法律法规、政府机关、司法机关要求
              </li>
              <li>
                <Text strong>服务提供商：</Text>与提供必要服务的技术服务提供商共享必要信息
              </li>
              <li>
                <Text strong>业务转让：</Text>如发生合并、收购、重组，我们可能转移相关信息
              </li>
            </ul>

            <Title level={3} className="mb-4">4. 信息存储</Title>
            <Paragraph>
              <Text strong>4.1 存储安全</Text><br />
              我们采取行业标准的安全措施保护您的信息：
            </Paragraph>
            <ul className="list-disc pl-6 mb-4 space-y-2">
              <li>SSL/TLS加密传输</li>
              <li>数据库加密存储</li>
              <li>访问权限控制</li>
              <li>定期安全审计</li>
              <li>防火墙和入侵检测系统</li>
            </ul>

            <Paragraph>
              <Text strong>4.2 存储期限</Text><br />
              我们仅在实现收集目的所需期间保留您的信息：
            </Paragraph>
            <ul className="list-disc pl-6 mb-4 space-y-2">
              <li>账户信息：在账户有效期间保留</li>
              <li>日志信息：保留6个月</li>
              <li>删除内容：保留30天后永久删除</li>
            </ul>

            <Title level={3} className="mb-4">5. 信息访问</Title>
            <Paragraph>
              <Text strong>5.1 用户权利</Text><br />
              您对自己的个人信息享有以下权利：
            </Paragraph>
            <ul className="list-disc pl-6 mb-4 space-y-2">
              <li>访问、更新和删除您的个人信息</li>
              <li>拒绝或撤回同意</li>
              <li>数据可携带性要求</li>
              <li>限制处理的权利</li>
              <li>反对处理的权利</li>
            </ul>

            <Paragraph>
              <Text strong>5.2 行使方式</Text><br />
              您可以通过以下方式行使您的权利：
            </Paragraph>
            <ul className="list-disc pl-6 mb-4 space-y-2">
              <li>通过账户设置页面</li>
              <li>发送邮件至 support@familytree.com</li>
              <li>联系客服热线（如有）</li>
            </ul>

            <Title level={3} className="mb-4">6. Cookies和类似技术</Title>
            <Paragraph>
              我们使用Cookie和类似技术来改善用户体验、分析服务使用情况。
            </Paragraph>
            <ul className="list-disc pl-6 mb-4 space-y-2">
              <li>您可以通过浏览器设置管理Cookie</li>
              <li>禁用Cookie可能影响某些功能的使用</li>
              <li>我们尊重您的"请勿跟踪"（DNT）设置</li>
            </ul>

            <Title level={3} className="mb-4">7. 儿童隐私保护</Title>
            <Paragraph>
              我们特别重视未满18周岁的未成年人（"儿童"）的隐私保护。
            </Paragraph>
            <ul className="list-disc pl-6 mb-4 space-y-2">
              <li>不会故意收集儿童的个人信息</li>
              <li>如发现收集了儿童信息，会立即删除</li>
              <li>监护人可以查看、更正或删除儿童的个人信息</li>
              <li>提供面向儿童的隐私教育内容</li>
            </ul>

            <Title level={3} className="mb-4">8. 隐私政策变更</Title>
            <Paragraph>
              我们可能不时更新本隐私政策。变更后的政策将在此页面公布，并在条款变更时通知用户。
            </Paragraph>
            <Paragraph className="mb-6">
              <Text strong>建议您定期查看本政策以了解我们如何保护您的信息。</Text>
            </Paragraph>

            <Title level={3} className="mb-4">9. 联系我们</Title>
            <Paragraph>如您对本隐私政策有任何疑问或建议，请联系我们：</Paragraph>
            <ul className="list-disc pl-6 mb-4 space-y-2">
              <li>邮箱：privacy@familytree.com</li>
              <li>客服热线：400-XXX-XXXX（如有）</li>
              <li>邮寄地址：（如有）</li>
            </ul>

            <div className="bg-green-50 p-4 rounded mb-6">
              <Text strong>最后更新日期：2026年4月10日</Text>
            </div>

            <Paragraph className="text-center text-gray-600">
              使用我们的服务即表示您同意本隐私政策中描述的做法。
            </Paragraph>
          </div>
        </Card>
      </div>
    </div>
  );
}
