import { Card, Typography, Button } from "antd";
import { SafetyOutlined } from "@ant-design/icons";

const { Title, Paragraph, Text } = Typography;

export default function TermsOfService() {
  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-4xl mx-auto">
        <Card
          title={
            <div className="flex items-center gap-2">
              <SafetyOutlined />
              <span>服务条款</span>
            </div>
          }
        >
          <div className="prose max-w-none">
            <Title level={2} className="mb-6">服务条款</Title>

            <Paragraph className="text-gray-600 mb-4">
              欢迎使用多家族族谱 SaaS 平台（以下简称"本平台"）。在使用本平台之前，请仔细阅读以下条款。
            </Paragraph>

            <Title level={3} className="mb-4">1. 服务说明</Title>
            <Paragraph>
              本平台是一个基于云的多家族族谱管理系统，提供家族历史记录、成员管理、可视化展示、数据导出等服务。
            </Paragraph>

            <Title level={3} className="mb-4">2. 用户注册</Title>
            <Paragraph>
              <Text strong>2.1 注册要求</Text><br />
              用户必须提供真实、准确、完整的注册信息，包括但不限于用户名、邮箱、密码等。
            </Paragraph>
            <Paragraph>
              <Text strong>2.2 账户安全</Text><br />
              用户应妥善保管账户信息和密码，对使用账户进行的一切活动承担责任。
            </Paragraph>
            <Paragraph>
              <Text strong>2.3 未成年人保护</Text><br />
              未满18周岁的未成年人应在监护人指导下使用本平台。
            </Paragraph>

            <Title level={3} className="mb-4">3. 用户行为规范</Title>
            <Paragraph>
              <Text strong>3.1 禁止行为</Text><br />
              用户不得利用本平台进行以下活动：
            </Paragraph>
            <ul className="list-disc pl-6 mb-4 space-y-2">
              <li>发布违法、有害、虚假、侵犯他人权益的信息</li>
              <li>盗用他人账户或身份信息</li>
              <li>恶意攻击、干扰或破坏平台运行</li>
              <li>未经授权访问或使用他人数据</li>
              <li>传播病毒、木马等恶意程序</li>
              <li>侵犯他人知识产权、肖像权、隐私权等合法权益</li>
            </ul>

            <Paragraph>
              <Text strong>3.2 数据准确性</Text><br />
              用户应确保录入的家族信息真实准确，不得故意提供虚假信息。
            </Paragraph>

            <Title level={3} className="mb-4">4. 知识产权</Title>
            <Paragraph>
              用户上传的内容（包括但不限于照片、文字、音频等）应确保不侵犯他人知识产权。
            </Paragraph>
            <Paragraph>
              本平台尊重知识产权，如发现侵权行为，有权采取删除内容、暂停账户等措施。
            </Paragraph>

            <Title level={3} className="mb-4">5. 隐私保护</Title>
            <Paragraph>
              本平台高度重视用户隐私，将按照《隐私政策》收集、使用、存储和保护用户信息。
            </Paragraph>
            <Paragraph>
              <Text strong>隐私政策</Text> 和本服务条款共同构成本平台的用户协议，具有同等法律效力。
            </Paragraph>

            <Title level={3} className="mb-4">6. 免责声明</Title>
            <Paragraph>
              在法律允许的最大范围内，本平台不对以下情况承担责任：
            </Paragraph>
            <ul className="list-disc pl-6 mb-4 space-y-2">
              <li>用户录入信息的真实性和准确性</li>
              <li>因用户操作不当导致的任何损失</li>
              <li>因不可抗力导致的服务中断或数据丢失</li>
              <li>第三方服务或内容的可用性</li>
            </ul>

            <Title level={3} className="mb-4">7. 服务变更</Title>
            <Paragraph>
              本平台保留随时修改或中断服务的权利，无需事先通知。
            </Paragraph>
            <Paragraph>
              <Text strong>通知方式</Text>：平台将通过公告、邮件等方式告知用户重要变更。
            </Paragraph>

            <Title level={3} className="mb-4">8. 服务终止</Title>
            <Paragraph>
              用户可随时终止使用本服务，平台也可因以下原因终止向用户提供服务：
            </Paragraph>
            <ul className="list-disc pl-6 mb-4 space-y-2">
              <li>用户严重违反服务条款</li>
              <li>用户提供的注册信息不真实</li>
              <li>平台认为必要的情况</li>
            </ul>

            <Title level={3} className="mb-4">9. 适用法律</Title>
            <Paragraph>
              本服务条款受中华人民共和国法律管辖，任何争议应通过友好协商解决。
            </Paragraph>

            <Title level={3} className="mb-4">10. 条款修改</Title>
            <Paragraph>
              本平台保留随时修改本条款的权利，修改后的条款一经公布即生效。
            </Paragraph>
            <Paragraph className="mb-6">
              <Text strong>继续使用本平台即表示您同意接受修改后的服务条款。</Text>
            </Paragraph>

            <div className="bg-blue-50 p-4 rounded mb-6">
              <Text strong>最后更新日期：2026年4月10日</Text>
            </div>

            <div className="text-center">
              <Button type="primary" onClick={() => window.history.back()}>
                我已阅读并同意
              </Button>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
}
