# 任务清单：项目文档统一中文化

**输入**: 来自 `/specs/003-docs-unify-zh/` 的设计文档
**前置条件**: plan.md（必需）、spec.md（用户故事必需）、research.md

**测试**: 本功能为纯文档翻译，测试以人工审阅和 Markdown 渲染验证为主，不包含自动化测试任务。

**组织方式**: 任务按用户故事分组，以便每个故事可以独立实施和测试。

## 格式：`[ID] [P?] [故事] 描述`

- **[P]**: 可并行运行（不同文件，无依赖）
- **[故事]**: 此任务属于哪个用户故事（例如 US1, US2）
- 在描述中包含具体文件路径

## 路径约定

- 本功能仅修改文档文件，不涉及代码变更
- 文件路径均为仓库根目录下的相对路径

---

## Phase 1: 准备工作

**目的**: 确认翻译范围和策略

- [x] T001 审阅 research.md 中的翻译策略决策（决策 1-6），确认专有名词保留英文、代码块内注释不翻译等规则

---

## Phase 2: 用户故事 1 - 阅读纯中文项目文档 (优先级: P1)

**目标**: 将项目中面向开发者的英文文档全部翻译为中文，使开发者无需在中文和英文之间切换

**独立测试**: 一名中文开发者仅凭中文文档完成项目了解、环境搭建、API 调用和部署操作

### 用户故事 1 的实施

- [x] T002 [P] [US1] 移除 README.md 中的 English Version 段落（从"## English Version"至文末），移除顶部的"中文版本 | English"切换链接，保留徽章和中文内容
- [x] T003 [P] [US1] 将 docs/api.md 中的英文说明性文字翻译为中文，保留代码块、端点路径和专有名词不变
- [x] T004 [P] [US1] 将 docs/deployment.md 中的英文说明性文字翻译为中文，保留命令行、配置项和专有名词不变
- [x] T005 [P] [US1] 将 frontend/tests/README.md 中的英文测试说明翻译为中文，保留命令行和文件名不变
- [x] T006 [P] [US1] 将 specs/001-family-tree-saas/checklists/requirements.md 中的英文检查项和说明翻译为中文
- [x] T007 [P] [US1] 将 specs/002-refine-requirements/checklists/requirements.md 中的英文检查项和说明翻译为中文
- [x] T008 [P] [US1] 将 specs/002-refine-requirements/research.md 中的 Decision/Rationale/Alternatives considered 等英文结构标题翻译为中文

**检查点**: 所有面向开发者的文档均为纯中文（专有名词和代码块除外），可独立审阅

---

## Phase 3: 用户故事 2 - 使用中文模板创建规范文档 (优先级: P2)

**目标**: 将 .specify/templates/ 下的英文模板翻译为中文，使未来生成的规范文档起点即为中文

**独立测试**: 打开任意模板文件，所有说明性文字和占位提示均为中文

### 用户故事 2 的实施

- [x] T009 [P] [US2] 将 .specify/templates/agent-file-template.md 中的英文模板内容翻译为中文，保留 [PLACEHOLDER] 格式
- [x] T010 [P] [US2] 将 .specify/templates/checklist-template.md 中的英文内容翻译为中文，保留 CHK 编号格式
- [x] T011 [P] [US2] 将 .specify/templates/constitution-template.md 中的英文示例和占位说明翻译为中文，保留 [PLACEHOLDER] 格式

**检查点**: 所有模板文件均为中文，未来使用模板生成新文档时将自动以中文为起点

---

## Phase 4: 验证与收尾

**目的**: 确保翻译质量和格式完好

- [x] T012 逐文件审阅翻译语义准确性，确认译文与原文含义一致，无遗漏或曲解（对应 FR-011）
- [x] T013 验证所有修改文件的 Markdown 渲染正常（标题层级、代码块高亮、链接可点击、表格对齐）
- [x] T014 验证 README.md 中的徽章和链接在移除英文段落后仍有效
- [x] T015 验证 docs/api.md 和 docs/deployment.md 中代码块、命令行和配置项与原文一致
- [x] T016 按 quickstart.md 中的验证步骤执行完整检查

---

## 依赖与执行顺序

### 阶段依赖

- **Phase 1（准备）**: 无依赖——可立即开始
- **Phase 2（US1）**: 依赖 Phase 1 完成（确认翻译策略）
- **Phase 3（US2）**: 依赖 Phase 1 完成（确认翻译策略）
- **Phase 4（验证）**: 依赖 Phase 2 和 Phase 3 全部完成

### 用户故事依赖

- **US1 (P1)**: Phase 1 完成后可开始——不依赖其他故事
- **US2 (P2)**: Phase 1 完成后可开始——与 US1 无依赖，可并行执行

### 并行机会

- Phase 2 中所有任务（T002-T008）均为不同文件，可全部并行执行
- Phase 3 中所有任务（T009-T011）均为不同文件，可全部并行执行
- Phase 2 和 Phase 3 可并行执行（不同文件集）

---

## 并行示例

```bash
# 同时启动 US1 的所有翻译任务：
任务: "移除 README.md 中的 English Version 段落"
任务: "将 docs/api.md 翻译为中文"
任务: "将 docs/deployment.md 翻译为中文"
任务: "将 frontend/tests/README.md 翻译为中文"
任务: "将 specs/001-.../checklists/requirements.md 翻译为中文"
任务: "将 specs/002-.../checklists/requirements.md 翻译为中文"
任务: "将 specs/002-.../research.md 结构标题翻译为中文"

# 同时启动 US2 的所有翻译任务：
任务: "将 agent-file-template.md 翻译为中文"
任务: "将 checklist-template.md 翻译为中文"
任务: "将 constitution-template.md 翻译为中文"
```

---

## 实施策略

### MVP 优先（仅用户故事 1）

1. 完成 Phase 1: 确认翻译策略
2. 完成 Phase 2: 翻译所有面向开发者的文档（US1）
3. **停下来验证**: 按 quickstart.md 检查 US1 涵盖的 7 个文件
4. 如就绪则提交

### 增量交付

1. Phase 1（策略确认）→ Phase 2（US1 翻译）→ 验证 → 提交
2. Phase 3（US2 模板翻译）→ 验证 → 提交
3. Phase 4（全量验证）→ 最终提交

---

## 注意事项

- [P] 任务 = 不同文件，无依赖，可并行
- [US1]/[US2] 标签将任务映射到特定用户故事以便追溯
- 每个用户故事可独立完成和审阅
- 翻译时保留所有代码块、命令行、配置项和专有名词的原文形式
- 代码块内的英文注释不在翻译范围内
- 模板占位符标记（如 `[PROJECT_NAME]`）保留英文格式
