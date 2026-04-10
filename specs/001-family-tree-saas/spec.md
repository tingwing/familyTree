# 功能规范：多家族族谱 SaaS 平台

**功能分支**: `001-family-tree-saas`
**创建日期**: 2026-04-10
**状态**: Draft - Updated based on Product Manager Review
**输入**: User description: "@doc/多家族族谱管理系统需求.docx ,主要需求在这个文件"

## 产品经理评估

**评估日期**: 2026-04-10
**状态**: ✅ All recommendations accepted and integrated into specification

**关键决策**:
1. **MVP Scope Redefined**: Reduced from 8 user stories to 2 core stories (Create/Manage Family Tree, Join Existing Family Trees) for Phase 1
2. **Phased Implementation**: 5-phase approach (3-4 months, 1-2 months, 3-6 months, 6 months, 9 months)
3. **Technology Stack Adjusted**: Consider PostgreSQL over MySQL for JSON support and better relationship queries
4. **Subscription Tiers Defined**: Detailed feature sets, pricing, and limitations for Free/Professional/Enterprise tiers
5. **AI Risk Management**: Self-hosted OCR prioritized with third-party fallback, staged AI assistant implementation
6. **Permission Matrix**: Detailed 5-role permission model with operation-level granularity
7. **Performance Targets Realigned**: Adjusted to realistic initial targets with scaling path
8. **Data Privacy Enhanced**: Comprehensive data classification, lifecycle management, and compliance framework
9. **Testing Strategy Expanded**: Unit (70%), Integration (40%), E2E, and AI-specific testing approaches
10. **Internationalization Phased**: Chinese-only MVP, bilingual in Phase 2, additional languages in Phase 3
11. **WeChat Integration Layered**: Web + basic login in MVP, full integration in Phase 4

**实施路线图**:
- **第一阶段（MVP - 3-4 个月）**: Core family tree creation/management + user auth + basic permissions + basic visualization + simple import/export
- **第二阶段（1-2 个月）**: Enhanced visualization formats + basic export + search/filtering + user management + settings
- **第三阶段（3-6 个月）**: AI genealogy recognition (self-hosted prioritized) + AI assistant (rules validation first) + WeChat Mini Program (basic)
- **第四阶段（6 个月）**: Complete WeChat integration + Advanced AI features + Multi-tier subscription system + Community features
- **Phase 5 (9 months)**: Internationalization expansion + Advanced data visualization + Third-party integrations + Enterprise features + API platform

## 澄清记录

### 会话 2026-04-10

- Q: 用户如何与多个族谱关联？一个用户可以是多个族谱的管理员吗？用户在不同族谱中的角色如何管理？ → A: 用户可以关联多个族谱，每个族谱独立管理角色和权限
- Q: 系统是否需要为所有关键操作（登录、族谱编辑、数据导出、AI 处理）提供统一的错误处理框架和加载状态反馈？ → A: 为所有关键操作提供统一的错误处理和加载状态框架
- Q: 当多个用户同时修改同一族谱数据时，系统应该采用什么冲突解决策略？ → A: 乐观锁机制，检测到冲突时提示用户重新加载并合并
- Q: AI 功能（OCR、自然语言处理）应该使用第三方 API 服务还是自托管模型？ → A: 优先使用第三方 API 服务，准备自托管方案作为备选
- Q: 系统应该对不同操作类型（登录、API 调用、数据导出、AI 使用）应用什么样的速率限制策略？ → A: 不需要速率限制策略
- Q: 系统在初始版本应该支持多语言吗？ → A: 从第一天起支持多语言（中文、英文）
- Q: 初始 MVP 版本应该包含哪些用户故事？ → A: MVP 包含所有 8 个用户故事
- Q: 每个订阅层级应该包含哪些具体功能和限制？ → A: 仅说明层级存在，细节全部后续确定
- Q: 系统中哪些家庭成员信息应该被视为敏感数据并需要特殊保护？ → A: 基本个人信息（姓名、联系方式）+ 隐私敏感字段（生物信息、财务信息）明确标记
- Q: 当 AI 服务失败或不可用时，系统应该如何处理？ → A: 优雅降级 + 重试机制 + 用户通知

### 会话 2026-04-10 (Updated)

- Q: 初始 MVP 范围应该包含哪些用户故事？ → A: MVP 仅包含 P1-1 和 P1-2（2 个核心用户故事），其他功能分阶段实施
- Q: 应该采用分阶段实施还是一次性全部实施？ → A: 5 阶段分阶段实施（3-4 个月、1-2 个月、3-6 个月、6 个月、9 个月）
- Q: 技术栈应该选择 MySQL 还是 PostgreSQL？ → A: 考虑使用 PostgreSQL 以获得更好的 JSON 支持和关系查询性能
- Q: AI 服务应该如何管理第三方依赖风险？ → A: 优先自托管 OCR 方案，第三方 API 作为备份；AI 助手分阶段实现（规则校验优先）
- Q: 订阅层级应该如何定义具体功能和限制？ → A: 明确定义每个层级的功能集、存储限制、AI 使用次数和定价
- Q: 初始版本是否必须支持多语言？ → A: MVP 仅中文，双语支持在第二阶段，国际扩展在第三阶段
- Q: 微信集成应该如何分阶段实施以降低风险？ → A: MVP 包含 Web + 微信登录，完整小程序和公众号集成在第四阶段
- Q: 权限模型应该如何设计细粒度控制？ → A: 使用 5 角色模型，操作级权限矩阵
- Q: 性能目标应该如何调整以符合实际情况？ → A: 初始目标降低到 500 并发用户，100 成员导出 30 秒，后续扩展到 1000
- Q: 数据隐私和合规性应该如何增强？ → A: 明确数据分类、数据生命周期管理、家庭纠纷处理流程、全面合规框架
- Q: 测试策略应该如何细分？ → A: 单元测试 70% 覆盖率、集成测试 40%、E2E 测试、AI 特定测试方法

## 用户场景与测试 *(必填）*

**Implementation Phases**:
- **第一阶段（MVP - 3-4 个月）**: Contains only P1-1 and P1-2 user stories for rapid market validation
- **第二阶段（1-2 个月）**: Enhanced visualization, basic export, search/filtering, user management
- **第三阶段（3-6 个月）**: AI recognition, AI assistant, WeChat Mini Program (basic)
- **第四阶段（6 个月）**: Complete WeChat integration, Advanced AI features, Subscription system, Community features
- **第五阶段（9+ 个月）**: Internationalization, Advanced data visualization, Third-party integrations, Enterprise features, API platform

### User Story 1 - Create and Manage Family Tree (Priority: P1 - MVP 核心)

用户可以注册账户并创建自己的族谱，输入详细的成员信息包括关系、生活事件和家族历史。用户可以以多种可视化格式（层级图、辐射图、传统竖排/横排）查看族谱。

****此优先级原因****: This is the core value proposition - without family tree creation and management, the system has no purpose. This delivers the primary user value immediately.

**独立测试**: Can be tested by a single user creating a family tree from scratch - they can register, create a family tree, add members with relationships, and view multiple chart formats without any other features.

**验收场景**:

1. **给定** a new user visits the platform, **当** they complete registration, **那么** they can create a family tree with basic information (family name, location)
2. **给定** a family tree exists, **当** a user adds a family member with name, gender, birth/death dates, and relationships, **那么** the member is saved and relationships are validated
3. **给定** a family tree has multiple members, **当** the user selects a view format (hierarchical/radiation/vertical/horizontal), **那么** the tree is displayed correctly in that format
4. **给定** a user adds family members, **当** there is a relationship conflict (e.g., parent born after child), **那么** the system displays an error and prevents saving
5. **给定** a family tree, **当** the user views family history (hall name, origin, migration history, family motto, family rules, family assets), **那么** all historical information is displayed correctly

---

### User Story 2 - Join Existing Family Trees (Priority: P1)

用户可以搜索并请求加入现有族谱，管理员审核并批准这些请求，用户根据家族关系获得适当权限。

****此优先级原因****: 多家族协作必不可少 - 个人族谱在没有能力连接亲属和现有族谱的情况下价值有限。

**独立测试**: Can be tested by two users - one creates a family tree as administrator, another searches for it, requests to join, and is approved with appropriate permissions.

**验收场景**:

1. **给定** a registered user, **当** they search for family trees by name or location, **那么** matching results are displayed
2. **给定** a user finds their family tree, **当** they submit a join request with their family relationship information, **那么** the request is queued for administrator review
3. **给定** an administrator receives join requests, **当** they review a request and approve/reject it, **那么** the user is notified and permissions are updated accordingly
4. **给定** an approved user, **当** they log in, **那么** they see the family tree with permissions matching their role (can view/edit based on role)
5. **给定** a user requests to join, **当** the request is rejected, **那么** they receive notification and the reason for rejection

---

#### 阶段调整

用户可以以多种格式导出族谱，包括封面、目录、世系图、成员列表和历史信息。

****此优先级原因****: 对分享和物理记录保存很重要，但用户最初可以在没有此功能的情况下获得价值。

**独立测试**: Can be tested by a user with a family tree - they can export in each format, verify the output is complete and properly formatted.

**验收场景**:

1. **给定** a family tree with members and history, **当** the user selects Word export, **那么** a downloadable .docx file is generated with proper formatting
2. **给定** a family tree, **当** the user selects PDF export, **那么** a downloadable PDF file is generated with correct layout and Chinese character support
3. **给定** a family tree, **当** the user selects Excel export, **那么** a downloadable Excel file is generated with member data in structured format
4. **给定** export options, **当** the user selects export scope (entire family/branch/filtered), **那么** only the selected members are included in the export
5. **给定** an exported document, **当** it is opened, **那么** it contains cover page, table of contents, lineage charts, member listings, and historical information with watermarks

---

### User Story 4 - AI Old Genealogy Recognition (Priority: P2)

用户可以上传老族谱记录的扫描图片或 PDF，系统通过 AI 进行纠偏、去噪、切页、对繁体字进行 OCR、提取成员信息和关系，并允许手动校正后导入。

****此优先级原因****: 数字化现有记录价值很高但需要重要的 AI/OCR 能力和手动校正工作流程。

**独立测试**: Can be tested by a user uploading a scanned genealogy page - the system processes it, displays extracted information, allows corrections, and successfully imports validated data.

**验收场景**:

1. **给定** a user has scanned genealogy images, **当** they upload the images, **那么** the system automatically corrects skew, reduces noise, and segments pages
2. **给定** uploaded images, **当** the system performs OCR, **那么** it correctly recognizes traditional Chinese characters and vertical text layout
3. **给定** processed images, **当** the AI extracts member information, **那么** it identifies names, relationships, birth/death dates, and other key information
4. **给定** extracted information, **当** the user reviews and manually corrects errors, **那么** corrections are saved and the information is ready for import
5. **给定** validated extracted information, **当** the user confirms import, **那么** the information is added to the family tree with appropriate relationships

---

### User Story 5 - AI Genealogy Assistant (Priority: P2)

Users can interact with an AI assistant that answers questions about genealogy knowledge, editing standards, naming conventions, and generation rules. Users can describe family members in natural language and the AI structures the information, detects conflicts, and suggests corrections.

****此优先级原因****: 增强用户体验并减少手动输入工作量但需要重要的 AI 能力。

**独立测试**: Can be tested by a user asking genealogy questions and describing family members in natural language - the AI provides accurate answers and correctly structures member information.

**验收场景**:

1. **给定** a user with a question about genealogy, **当** they ask the AI assistant, **那么** they receive accurate, professional answers based on genealogy knowledge
2. **给定** a user describing a family member in natural language, **当** the AI processes the description, **那么** it extracts and structures member information (name, gender, relationships, dates, etc.)
3. **给定** existing family tree data, **当** the user adds new information, **那么** the AI detects conflicts (contradictory relationships, missing information, duplicate names) and suggests corrections
4. **给定** duplicate family members, **当** the AI detects them, **那么** it suggests potential matches and allows the user to merge or keep separate
5. **给定** a user asks about editing standards or naming conventions, **那么** the AI provides accurate guidance based on professional genealogy practices

---

### User Story 6 - WeChat Mini Program Integration (Priority: P2)

用户可以通过微信小程序访问族谱功能，包括查看族谱、加入族谱、查看公告、扫二维码连接亲属、访问纪念堂。系统与微信公众号集成推送通知和支付。

****此优先级原因****: 对中国市场渗透和用户便利至关重要，但核心 web 平台最初可以在没有微信集成的情况下运行。

**独立测试**: Can be tested by a user accessing the Mini Program through WeChat - they can log in, view family trees, perform key actions, and receive notifications.

**验收场景**:

1. **给定** a WeChat user, **当** they access the Mini Program, **那么** they can log in using WeChat authorization with unified account via UnionID
2. **给定** a logged-in WeChat user, **当** they view their family tree, **那么** they can see member information, lineage charts, and basic editing features
3. **给定** a WeChat user, **当** they scan a QR code from a relative, **那么** they can connect and establish family relationships
4. **给定** family announcements, **当** they are published, **那么** relevant users receive push notifications through WeChat Official Account
5. **给定** a WeChat user, **当** they access the memorial hall, **那么** they can view and manage memorial information for deceased family members

---

### User Story 7 - Subscription and Billing (Priority: P3)

系统支持三级会员（免费、专业、旗舰），不同功能访问级别。用户可以升级/降级订阅，管理支付方式，系统处理订单处理、支付验证和订阅过期。

****此优先级原因****: 对商业可行性至关重要，但可以在核心功能得到证明并建立用户采用后添加。

**独立测试**: Can be tested by a user managing their subscription - they can view plans, upgrade to a paid tier, process payment, and receive appropriate feature access.

**验收场景**:

1. **给定** a free user, **当** they view subscription plans, **那么** they see clear differences between Free, Professional, and Enterprise tiers
2. **给定** a user selecting a paid plan, **当** they complete payment through WeChat Pay, **那么** their subscription is activated with appropriate features and expiration date
3. **给定** a paid subscriber, **当** their subscription expires, **那么** they are downgraded to the Free tier with appropriate feature restrictions
4. **给定** a paid subscriber, **当** they attempt a premium feature (e.g., AI recognition), **那么** the system verifies their subscription and allows access if valid
5. **给定** an administrator, **当** they view subscription reports, **那么** they see metrics on active subscriptions, revenue, and payment history

---

### User Story 8 - Community and Engagement (Priority: P3)

用户可以邀请亲属加入族谱，参与家族公告和纪念活动，访问纪念堂，查看家族统计（人数、辈分分布、迁徙模式）。

****此优先级原因****: 增强用户参与和保留，但与核心族谱功能是补充。

**独立测试**: Can be tested by users participating in community features - they can send invitations, post announcements, create memorials, and view statistics.

**验收场景**:

1. **给定** a family tree member, **当** they invite relatives via invitation code or link, **那么** the invited relatives receive the invitation and can join the family tree
2. **给定** family administrators, **当** they publish announcements, **那么** all family members receive notifications and can view the announcements
3. **给定** deceased family members, **当** users create memorials, **那么** the memorial hall displays memorial information and allows relatives to pay respects
4. **给定** a family tree, **当** users view family statistics, **那么** they see data on total members, generation distribution, and migration patterns
5. **给定** family members, **当** they interact with community features (comments, likes, shares), **那么** engagement activities are tracked and displayed

---

### 边缘案例

- 当用户试图删除族谱的最后管理员时会发生什么？
- 系统如何处理具有相似信息的重复族谱成员条目？
- 当族谱数据超过订阅层级的存储限制时会发生什么？
- 当多个用户同时修改同一族谱数据时系统如何处理并发编辑冲突？（已解决：乐观锁机制，检测冲突并提示合并）
- 当 OCR 识别失败或产生不可靠结果时会发生什么？（已解决：优雅降级 + 重试 + 用户通知）
- 系统如何处理微信 API 不可用或支付处理失败？
- 当用户请求导出非常大的族谱（数千成员）时会发生什么？
- 系统如何处理来自不同源的冲突信息的族谱？
- **错误处理场景**:
  - Login failures due to invalid credentials, account lockout, or system unavailability
  - Data submission failures due to validation errors, network issues, or concurrent modification conflicts
  - Export generation failures due to large data volume, insufficient resources, or formatting errors
  - AI processing failures due to service unavailability, timeout, or invalid input formats (Resolved: Graceful degradation + retry + user notification)
- **AI 服务故障处理**:
  - Graceful degradation when third-party AI services (OCR, natural language processing, AI assistant) are unavailable
  - Automatic retry mechanism with exponential backoff for transient failures
  - User notifications when AI services are experiencing issues or extended downtime
  - Alternative workflow options when AI features are temporarily unavailable
- **加载状态场景**:
  - User authentication and authorization during login and session management
  - Data loading for family tree visualization and member information display
  - Asynchronous operation status updates for exports, OCR processing, and AI assistant queries
  - File upload progress tracking for old genealogy record submissions

## 需求 *(必填）*

### 功能需求

- **FR-001**: 系统必须支持多租户数据隔离，每个族谱的数据与其他安全分离
- **FR-002**: 用户可以关联多个族谱，每个族谱独立管理角色和权限
- **FR-003**: 系统必须支持用户注册和邮箱/密码或微信授权登录
- **FR-003-A**: 系统必须从初始版本起支持双语用户界面（中文和英文）
- **FR-005**: 用户必须能够创建族谱，包括族名、地点和基本元数据
- **FR-006**: 用户必须能够添加、编辑和删除族谱成员，包括综合信息（姓名、性别、生卒日期、辈分、关系、配偶、父母、子女、官职、墓葬、传记）
- **FR-007**: 系统必须支持多种关系类型（父母、子女、配偶、兄弟姐妹）并进行适当验证
- **FR-008**: 系统必须防止关系冲突（如父母出生在子女之后、循环关系）
- **FR-009**: 系统必须生成并显示多种格式的族谱可视化（层级图、辐射图、传统竖排布局、传统横排布局）
- **FR-010**: 系统必须支持族谱内的支系拆分/合并
- **FR-011**: 系统必须支持基于辈分的排序和成员排名
- **FR-012**: 系统必须检测重名并建议潜在匹配
- **FR-013**: 系统必须支持家族历史管理（堂号、祖籍、迁徙史、家训、族规、族产）
- **FR-014**: 用户必须能够搜索现有族谱并请求加入
- **FR-015**: 管理员必须能够审核并批准/拒绝加入请求
- **FR-016**: 系统必须支持基于角色的权限（超级管理员、族长、修谱师、成员、访客）
- **FR-017**: 系统必须支持针对不同用户操作的细粒度权限控制
- **FR-018**: 系统必须将族谱导出为 Word 格式并具有专业布局
- **FR-019**: 系统必须将族谱导出为 PDF 格式并具有中文字符支持
- **FR-020**: 系统必须将族谱导出为 Excel 格式并具有结构化成员数据
- **FR-021**: 导出文档必须包含封面、目录、世系图、成员列表和历史信息
- **FR-022**: 系统必须支持导出范围选择（全族/支系/筛选）
- **FR-023**: 导出文档必须包含安全水印
- **FR-024**: 系统必须接受上传的老族谱记录图片或 PDF
- **FR-025**: 系统必须处理上传的图片（纠偏、去噪、切页）
- **FR-026**: 系统必须对繁体字进行 OCR，包括竖排文字（从右到左）
- **FR-027**: 系统必须从处理的图片中提取成员信息和关系
- **FR-028**: 用户必须能够在导入前审核并手动更正提取的信息
- **FR-029**: 系统必须提供族谱知识问答和指导的 AI 助手
- **FR-030**: Users MUST be able to describe family members in natural language and have the AI structure the information
- **FR-031**: 系统必须检测关系冲突、缺失信息和重名并提供建议
- **FR-032**: 系统必须包含专业族谱知识库供 AI 参考
- **FR-033**: 用户必须能够通过微信小程序访问族谱功能
- **FR-034**: 系统必须支持微信授权登录并使用 UnionID 账户统一
- **FR-035**: 系统必须支持微信二维码扫描以连接亲属
- **FR-036**: 系统必须支持通过微信公众号的推送通知
- **FR-037**: 系统必须支持微信支付用于订阅支付和 AI 使用费用
- **FR-038**: 系统必须支持三级订阅层级（免费、专业、旗舰）
- **FR-039**: 系统必须基于订阅层级限制高级功能（高清导出、AI 识别、AI 助手使用、多管理员、自定义域名）
- **FR-040**: 系统必须处理订阅订单、验证支付并管理过期日期
- **FR-041**: 用户必须能够管理他们的订阅和支付方式
- **FR-042**: 系统必须支持通过邀请码或链接的亲属邀请
- **FR-043**: 系统必须支持带通知的家族公告
- **FR-044**: 系统必须支持已故族谱成员的纪念堂
- **FR-045**: 系统必须显示家族统计（人数、辈分分布、迁徙模式）
- **FR-046**: 系统必须跟踪参与活动（评论、点赞、分享）
- **FR-047**: 系统必须支持带更改追踪的版本管理
- **FR-048**: 系统必须支持恢复（回收站）并防止意外删除
- **FR-049**: 系统必须记录所有用户操作（登录、数据操作、导出、AI 使用、审核）
- **FR-050**: 系统必须为所有关键操作（登录、族谱编辑、数据导出、AI 处理）提供统一错误处理框架
- **FR-051**: 系统必须为所有用户可见操作提供一致的加载状态反馈
- **FR-052**: 系统必须实现乐观锁用于并发编辑，检测冲突并提示用户重新加载并合并更改
- **FR-053**: 系统必须分类并标记敏感数据类型（基本信息：姓名、联系方式；隐私敏感：生物信息、财务信息）
- **FR-054**: 系统必须对敏感数据类型应用增强保护措施（加密、访问日志、限制查看）
- **FR-055**: 系统必须实现 AI 服务故障（OCR、自然语言处理、AI 助手）的优雅降级并具有自动重试机制
- **FR-056**: 系统必须在 AI 服务不可用或遇到问题时提供用户通知

### 关键实体

- **User**: 已注册系统用户，具有认证凭据、订阅状态和权限；可以关联多个族谱，每个族谱具有独立角色
- **FamilyTree**: 租户隔离的家族组织，包含成员、历史和设置
- **FamilyMember**: 族谱中的个人，具有个人信息、关系和生活事件
- **Relationship**: 族谱成员之间的连接（父母、子女、配偶、兄弟姐妹）并具有验证规则
- **JoinRequest**: 用户加入现有族谱的申请，等待管理员审核
- **ExportJob**: 生成各种格式文档的异步导出任务
- **OCRDocument**: 用于 AI 处理的上传图片或 PDF 文件，带有提取的成员信息
- **AIConversation**: 用户与 AI 助手问答和自然语言处理的交互会话
- **Subscription**: 用户订阅记录，带有层级、支付信息和过期日期
- **Announcement**: 家族范围的通信消息，带有创建时间和目标受众
- **Memorial**: 已故族谱成员的数字纪念条目，带有致敬和活动

## 成功标准 *(必填）*

### Measurable Outcomes

#### Phase 1 (MVP - 3-4 months)

- **SC-001-1**: 用户可以在首次使用时 15 分钟内完成 10+ 成员的族谱创建
- **SC-002-1**: System can handle 500 concurrent users without performance degradation (response times under 2 seconds)
- **SC-003-1**: System supports 1,000 family trees with proper data isolation and no cross-tenant data leakage
- **SC-004-1**: 100% of users can successfully join an existing family tree on first attempt
- **SC-005-1**: System maintains 99.5% uptime for critical features (login, data viewing, member editing)
- **SC-006-1**: User satisfaction score is 4.0+ out of 5 for core family tree features
- **SC-007-1**: 100 active users in first month, 50% month-over-month growth
- **SC-008-1**: 安全审计显示无 OWASP Top 10 漏洞 (Phase 1 critical paths)
- **SC-009-1**: Test coverage for critical paths (user authentication, data operations, relationship validation) exceeds 70%

#### Phase 2-5 (All Phases)

- **SC-001-2**: Export generation for 100 members completes in under 30 seconds for PDF, 20 seconds for Excel
- **SC-002-2**: 系统可以处理 1,000 并发用户而不性能下降（响应时间低于 2 秒）
- **SC-003-2**: OCR recognition accuracy for clean printed documents is 95%, handwritten 70%, damaged 50%
- **SC-004-2**: AI assistant provides accurate answers to genealogy knowledge questions 90%+ of time for rule validation, 80%+ for complex queries
- **SC-005-2**: System supports 5,000 family trees with proper data isolation and no cross-tenant data leakage
- **SC-006-2**: System maintains 99.7% uptime for critical features
- **SC-007-2**: User satisfaction score is 4.5+ out of 5 for enhanced features
- **SC-008-2**: Subscription conversion rate from Free to paid tiers is 8%+ within 30 days of registration
- **SC-009-2**: Test coverage for critical paths exceeds 70% (unit), 40% (integration)
- **SC-010-2**: Average time to resolve join requests is under 24 hours


## 假设

- 用户具有基本互联网连接和现代网络浏览器
- 目标用户主要为熟悉传统族谱概念的中文用户
- 系统在 MVP（第一阶段）中仅支持中文用户界面，第二阶段中支持双语，其他语言推迟到第三阶段
- 初始 MVP 仅包含 2 个核心用户故事（P1-1、P1-2）用于快速市场验证，其他功能采用分阶段方法添加
- 微信集成对中国市场渗透至关重要但采用分阶段实施以降低平台依赖风险
- AI 服务策略：优先自托管 OCR（开源模型），第三方 API 作为备份；AI 助手分阶段实施（规则校验优先，自然语言处理后续）
- 支付处理将主要使用微信支付，国际用户可提供邮件发票选项
- 订阅层级功能限制、定价和具体配额在订阅层级章节中有详细定义
- 免费层级的限制设置为鼓励升级而不阻止基本功能（50 成员、100MB 存储）
- 隐私要求符合中国《个人信息保护法》和《数据安全法》，并具有用于数据生命周期、争议解决和可移植性的全面框架
- 敏感数据分类：基本信息（姓名、联系方式），敏感（身份证、地址、传记），高度敏感（生物信息、财务、家族争议）
- 使用开源模型自托管 OCR（PaddleOCR）以控制成本并确保数据隐私
- 初始部署使用 PostgreSQL（优于 MySQL，用于 JSON 支持和关系查询性能）
- 系统部署使用容器化（Docker），并具有支持 10,000+ 族谱的数据库分片能力
- 族谱平均 100-500 成员，一些大树超过 1,000 成员
- OCR 处理将由于计算要求而异步，并具有队列管理和重试机制
- AI 服务具有优雅降级：当 AI 功能宕机时核心功能仍然可用

## 订阅层级 *(详细定义）*

### Free Tier (¥0/month)

**Included Features**:
- Create and manage up to 50 family members
- 100MB storage space
- PDF export only (no watermarks)
- Basic hierarchical chart visualization
- User authentication and basic permissions
- Join up to 1 family tree
- Search family trees (limited results)

**Limitations**:
- No AI recognition or assistant features
- No Excel/Word export
- No WeChat Mini Program access
- No custom domain
- Maximum 1 administrator
- 10 AI assistant queries per month
- 0 OCR recognition attempts per month

### Professional Tier (¥99/month)

**Included Features**:
- Create and manage up to 500 family members
- 2GB storage space
- All export formats (Word, PDF, Excel) with watermarks
- Multiple visualization formats (hierarchical, radiation, vertical, horizontal)
- Advanced permissions and user management
- Join up to 3 family trees
- Advanced search with filters
- 5 OCR recognition attempts per month
- 100 AI assistant queries per month
- Basic AI assistant features (rules validation, conflict detection)
- WeChat Mini Program access (view-only)
- Up to 3 administrators

**Excluded Features**:
- Advanced AI assistant (natural language processing)
- No custom domain
- No AI usage tracking beyond limits

### Enterprise Tier (¥299/month)

**Included Features**:
- Unlimited family members
- 10GB storage space
- All export formats without watermarks
- All visualization formats
- Full permissions and administrative controls
- Unlimited family tree joins
- Advanced search with analytics
- Unlimited AI assistant queries
- 50 OCR recognition attempts per month
- Advanced AI assistant features (natural language processing, smart suggestions)
- WeChat Mini Program (full access including editing)
- WeChat Official Account integration
- Unlimited administrators
- Custom domain support
- Priority support
- Advanced reporting and analytics
- API access for enterprise integrations

**Conversion Strategies**:
- Free users receive 7-day Professional tier trial
- Annual payment offers 20% discount
- Family/group plans available (contact sales for details)

## 权限矩阵

| Operation | Super Administrator | Family Head | Genealogy Editor | Member | Guest |
|-----------|------------------|-------------|-----------------|--------|-------|
| Create family tree | ✅ | ✅ | ❌ | ❌ | ❌ |
| Add/edit family members | ✅ | ✅ | ✅ | ❌ | ❌ |
| View family tree | ✅ | ✅ | ✅ | ✅ | ✅ |
| Export family tree | ✅ | ✅ | ❌ | ❌ | ❌ |
| Delete family members | ✅ | ✅ | ❌ | ❌ | ❌ |
| Approve join requests | ✅ | ✅ | ❌ | ❌ | ❌ |
| Manage users | ✅ | ❌ | ❌ | ❌ | ❌ |
| AI features usage | ✅ | ✅ | ✅ | ❌ | ❌ |
| View subscription management | ✅ | ❌ | ❌ | ❌ | ❌ |
| Download system reports | ✅ | ❌ | ❌ | ❌ | ❌ |

## 测试策略 *(扩展）*

### Unit Testing (Target 70% Coverage)

**Scope**:
- Data models and relationship validation logic
- Permission checking and authorization logic
- Input validation and sanitization functions
- Date formatting and generation calculation utilities
- Utility functions (name processing, relationship helpers)
- Configuration and settings management
- Encryption and security functions

**Approach**:
- Test-driven development (TDD) for critical business logic
- Mock external dependencies (WeChat API, AI services) for isolation
- Test edge cases and boundary conditions
- Code coverage reporting enforced

### Integration Testing (Target 40% Coverage)

**Scope**:
- Complete user journeys (registration → create family tree → add members → export)
- API endpoint integration and validation
- Database transaction and rollback scenarios
- External service integration (WeChat login, OCR processing)
- Cross-family tree data isolation
- Subscription tier enforcement and feature gating

**Approach**:
- Test environment with real services (mocked only for failure scenarios)
- User journey automation with realistic test data
- Performance and load testing for critical paths
- Security testing (OWASP Top 10 validation)

### End-to-End Testing (E2E)

**Critical User Scenarios** (Minimum 10 scenarios):
1. New user registration → family tree creation → member addition → basic visualization
2. User searches family tree → submits join request → admin approval → access granted
3. User uploads old genealogy → OCR processing → manual correction → data import
4. User asks AI assistant question → receives accurate answer
5. User exports family tree → verifies PDF generation and download
6. Administrator approves join request → user receives notification and accesses tree
7. User attempts premium feature without subscription → upgrade prompt and payment flow
8. Concurrent edit conflict → system detection → merge prompt → successful resolution
9. User deletes last administrator → system prevents deletion → prompts for new admin assignment
10. WeChat user login → mini program access → tree viewing

**Browser and Device Testing**:
- Chrome, Safari, Edge, Firefox (latest versions)
- Mobile devices (iOS, Android)
- Screen size responsiveness (mobile, tablet, desktop)
- Touch and mouse interaction flows

### AI-Specific Testing

**OCR Recognition Testing**:
- Sample set of 1,000+ documents with varying quality:
  - Clear printed documents (target 95% accuracy)
  - Hand-written documents (target 70% accuracy)
  - Damaged/faded documents (target 50% accuracy)
  - Vertical text layout documents (target 85% accuracy)
- Performance testing with various file sizes (10MB - 100MB)
- Character encoding and traditional Chinese character handling

**AI Assistant Testing**:
- Knowledge base accuracy testing (100+ questions per category)
- Natural language processing evaluation (50+ varied descriptions)
- Conflict detection validation (edge cases and real-world scenarios)
- Response time testing (target < 3 seconds for 90% of queries)
- Hallucination and inappropriate response filtering

### Performance Testing

**Load Testing Targets**:
- Phase 1: 500 concurrent users, < 2s response time
- Phase 2: 1,000 concurrent users, < 2s response time
- Phase 3-4: 5,000 concurrent users, < 2s response time
- Phase 5: 10,000 concurrent users, < 2s response time

**Performance Scenarios**:
- Large family tree viewing (1,000+ members)
- Bulk member import (100+ members)
- Export generation (large PDFs)
- OCR processing queue management
- Real-time collaborative editing

## 数据隐私框架

### Data Classification

**Level 1 - Basic Personal Information**:
- Name, gender, birth/death dates
- Generation, family role
- Basic contact information (email, phone)

**Level 2 - Sensitive Personal Information**:
- ID card number, address, detailed location
- Biographical information, career details
- Family history details (some cultural sensitivity)

**Level 3 - Highly Sensitive Information**:
- Biometric information (rare in genealogy but possible)
- Financial information (inheritance records, asset documentation)
- Private family disputes or conflicts
- Health/medical information (if included)

### Data Lifecycle Management

**User Account Deletion**:
- 30-day soft delete period with account reactivation option
- After 30 days: permanent deletion with anonymization
- User data export available before deletion
- Family tree ownership transfer option available

**Family Tree Data Deletion**:
- Requires all family members deletion or owner reassignment
- Historical data retained for 90 days in anonymized form (compliance requirement)
- Permanent deletion with admin approval and audit trail

**Data Portability**:
- Complete data export in standard JSON/CSV format
- Data structure documentation for third-party tool compatibility
- API access for programmatic data export

**Family Dispute Resolution**:
- Data freeze functionality for contested family tree sections
- Independent validation process with family tree expert review
- Appeals process and escalation path
- Data rollback capability after resolution

### Compliance Framework

**Personal Information Protection Law Compliance**:
- Explicit consent collection with clear opt-out options
- Data minimization principle (collect only necessary data)
- Right to access and correction within 30 days
- Data breach notification within 72 hours
- Regular security assessments and penetration testing

**Data Security Law Compliance**:
- Data classification and labeling system
- Access control and logging for sensitive data
- Encryption standards (AES-256 for sensitive data at rest, TLS 1.3 in transit)
- Regular backups with geographic distribution
- Incident response procedures and drills

## 风险管理

### Platform Dependency Risks

**WeChat Dependency**:
- **Risk**: Policy changes, account freezes, API cost increases
- **Mitigation**:
  - Email/password authentication as fallback
  - Subscription management dashboard for payment failures
  - Feature gating to disable WeChat-dependent features during outages
  - Alternative notification channels (email, SMS)

**AI Service Dependency**:
- **Risk**: Third-party API cost overruns, service degradation, data privacy concerns
- **Mitigation**:
  - Self-hosted OCR as primary solution (open-source models)
  - Third-party API with rate limiting and cost monitoring
  - AI features can be disabled without affecting core functionality
  - Clear user consent for data processing

### Scalability Risks

**Database Performance**:
- **Risk**: Relationship queries become slow with 10,000+ members and 10,000+ trees
- **Mitigation**:
  - Database sharding by family tree tenant
  - Caching layer (Redis) for frequent queries
  - Materialized views for hierarchical queries
  - Query optimization and indexing strategy

**Storage Costs**:
- **Risk**: Document storage (OCR uploads, exports) becomes expensive
- **Mitigation**:
  - Automated cleanup of temporary OCR files (7 days)
  - Export file retention limits (30 days)
  - Tier-based storage quotas with overage notification
  - CDN integration for static file delivery

## 运营需求

### Content Moderation

**User-Generated Content**:
- Family member biographies and descriptions
- Family announcements and comments
- Memorial tributes and messages

**Moderation Approach**:
- Automated profanity filter
- Spam detection for repeated content
- Flag system for sensitive topics
- Human review queue for flagged content (SLA: 24 hours)
- User reporting mechanism for inappropriate content

### User Support System

**Support Channels**:
- In-app help center with searchable knowledge base
- Email support (24-hour response SLA for paid users, 48 hours for free)
- WeChat customer service integration
- Priority support for Enterprise customers

**Support Triage**:
- Automated FAQ and chatbot for common issues
- Tier-2 support team for technical issues
- Tier-1 support for business and billing questions
- Escalation path to product team for feature requests

### Monitoring and Analytics

**System Metrics**:
- Real-time monitoring of API response times
- Database query performance tracking
- OCR processing queue depth and throughput
- User engagement metrics (DAU, MAU, session duration)
- Conversion funnel tracking (registration → join → subscription)

**Business Metrics**:
- Subscription conversion rates by tier
- Feature usage patterns (OCR, AI assistant, exports)
- Family tree growth rates and retention
- Churn analysis and cancellation reasons
- Revenue per user and ARPU (Average Revenue Per User)

**Alerting**:
- System availability degradation (response time > 3s for > 5 minutes)
- OCR processing failures (error rate > 10% for 1 hour)
- WeChat API failure rate (> 5% errors for 10 minutes)
- Database connection issues or high CPU/memory usage
- Security event detection (unusual login patterns, permission changes)

---

## 测试执行要求 *(必填）*

### 核心原则

**强制执行顺序**：每开发完成一个模块必须做单元测试，单元测试成功之后再做下一个任务。

#### 测试驱动的开发流程

**后端模块（Python）**：
1. **编写代码**：实现 Model/Service/API 层
2. **编写单元测试**：使用 pytest 编写所有公共方法的测试
   - 必须覆盖所有公共方法
   - 必须覆盖边界情况
   - 必须覆盖错误处理
3. **运行测试**：`pytest tests/unit/test_module.py`
   - 所有测试必须通过（100% pass rate）
   - 无测试跳过（no skipped tests）
   - 无测试挂起（no xfailed tests）
   - 覆盖率必须达到模块目标
4. **提交代码**：git commit（必须包含测试文件）
5. **开始下一个模块**：重复步骤 1-4

**前端模块（React/TypeScript）**：
1. **编写组件代码**：实现 Component/Hook/State
2. **编写单元测试**：使用 Jest 编写组件和 Hook 的测试
   - 必须覆盖所有用户交互场景
   - 必须覆盖状态变化逻辑
   - 必须覆盖错误处理
3. **运行测试**：`npm test -- tests/unit/test_component.tsx`
   - 所有测试必须通过（100% pass rate）
   - 无测试跳过
   - 无测试挂起
   - 覆盖率必须达到模块目标
4. **提交代码**：git commit（必须包含测试文件）
5. **开始下一个模块**：重复步骤 1-4

#### 集成测试执行时机

```
触发条件：
    ├─ 所有单元模块开发完成
    ├─ 所有单元测试通过
    ├─ 所有代码已提交到版本控制
    └─ CI/CD 单元测试流水线通过
         │
         ▼
    开始集成测试
         │
         │
    ├─ 测试模块间交互
    ├─ 测试 API 端到端流程
    ├─ 测试数据库完整性
    ├─ 测试缓存策略
    └─ 测试并发场景
         │
         ▼
    所有集成测试通过？
         ├─ 是 → 可以开始 E2E 测试
         └─ 否 → 修复集成测试失败
```

#### E2E 测试执行时机

```
触发条件：
    ├─ 所有集成测试通过
    ├─ 功能开发完成
    └─ CI/CD 集成测试流水线通过
         │
         ▼
    开始 E2E 测试
         │
         ├─ 测试关键用户旅程
         ├─ 测试跨浏览器兼容性
         ├─ 测试移动端响应式
         └─ 测试性能指标
         │
         ▼
    所有 E2E 测试通过？
         ├─ 是 → 可以部署到 staging
         └─ 否 → 修复 E2E 测试失败
```

### 测试覆盖率要求（按模块）

#### 后端模块覆盖率标准

| 模块类型 | 目标覆盖率 | 说明 | 失败后果 |
|---------|-----------|------|---------|
| **Model 层** | 80% | 数据模型、关系、验证 | ❌ 阻止合并到主分支 |
| **Service 层** | 75% | 业务逻辑、关系验证 | ❌ 阻止合并到主分支 |
| **API 层** | 70% | 端点处理、错误处理 | ❌ 阻止合并到主分支 |
| **Utils 层** | 80% | 工具函数、日期处理 | ❌ 阻止合并到主分支 |
| **后端总体** | 70% | 整体平均 | ❌ 阻止 MVP 发布 |

#### 前端模块覆盖率标准

| 模块类型 | 目标覆盖率 | 说明 | 失败后果 |
|---------|-----------|------|---------|
| **Components 层** | 75% | UI 组件、表单组件 | ❌ 阻止合并到主分支 |
| **Services 层** | 70% | API 客户端、状态管理 | ❌ 阻止合并到主分支 |
| **Utils 层** | 80% | 工具函数、验证 | ❌ 阻止合并到主分支 |
| **Hooks 层** | 70% | 自定义 Hooks | ❌ 阻止合并到主分支 |
| **前端总体** | 70% | 整体平均 | ❌ 阻止 MVP 发布 |

### 测试失败处理流程

#### 单元测试失败

```
单元测试失败
    │
    ├─> 是否逻辑错误？
    │   ├─ 是 → 修复代码，重新运行测试
    │   └─ 否 → 检查测试代码
    │
    └─> 是否测试代码错误？
        ├─ 是 → 修复测试代码，重新运行测试
        └─ 否 → 检查环境配置
```

**修复要求**：
- ✅ 修复后的测试必须通过
- ✅ 覆盖率不能下降
- ✅ 不能跳过测试修复

#### 集成测试失败

```
集成测试失败
    │
    ├─> 是否 API 接口变更？
    │   ├─ 是 → 更新 API 契约，修复集成测试
    │   └─ 否 → 检查环境配置
    │
    ├─> 是否数据库数据问题？
    │   ├─ 是 → 清理测试数据，修复 seed
    │   └─ 否 → 检查测试环境
    │
    └─> 是否并发/竞态条件？
        ├─ 是 → 添加锁或重试逻辑
        └─ 否 → 检查代码逻辑
```

#### CI/CD 质量门禁

| 门禁类型 | 条件 | 失败操作 |
|---------|------|---------|
| **单元测试** | 任意测试失败或覆盖率不达标 | ❌ 阻止代码合并 |
| **集成测试** | 任意测试失败 | ❌ 阻止代码合并 |
| **代码质量** | SonarQube 评级 < B | ❌ 阻止代码合并 |
| **安全扫描** | 发现高危漏洞 | ❌ 阻止代码合并 |
| **性能测试** | 未通过基准线 | ⚠️ 警告但允许合并 |
| **构建失败** | 编译错误或构建超时 | ❌ 阻止代码合并 |

### 测试报告要求

每个模块完成时必须提供：

1. **单元测试报告**（pytest/Jest）
   - 测试用例数、通过数、失败数
   - 覆盖率报告（语句、分支、行）
   - 执行时间

2. **代码质量报告**（SonarQube）
   - 代码重复率
   - 代码复杂度
   - 技术债务分数
   - 安全漏洞扫描结果

3. **性能报告**（locust）
   - 响应时间统计
   - 并发用户数
   - 错误率

### 禁止行为

**严格禁止的行为**：
- ❌ 在单元测试未通过时提交代码到主分支
- ❌ 在集成测试未通过时开始新模块开发
- ❌ 在测试覆盖率不达标时合并 PR
- ❌ 跳过测试以加快开发速度
- ❌ 使用 `pytest.skip` 或 `test.skip` 除非有正当理由
- ❌ 临时注释掉失败的测试

**正当理由示例**：
- ✅ 等待外部依赖修复（如第三方 API）
- ✅ 需要环境配置调整
- ✅ 已知的不影响功能的 bug

