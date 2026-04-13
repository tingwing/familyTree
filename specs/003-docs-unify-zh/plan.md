# 实施计划：项目文档统一中文化

**分支**: `003-docs-unify-zh` | **日期**: 2026-04-13 | **规范**: [spec.md](./spec.md)
**输入**: 来自 `/specs/003-docs-unify-zh/spec.md` 的功能规范

## 摘要

将项目中 10 个含英文内容的文档文件统一翻译为中文，消除中英文混杂的阅读障碍。主要工作包括：移除 README.md 的英文段落、翻译 docs/ 下的全英文技术文档、翻译测试说明和检查清单、中文化 .specify/templates/ 下的模板。所有翻译保留代码块、命令行、配置项和技术专有名词的原文形式。

## 技术上下文

**语言/版本**: 不适用（纯文档任务）
**主要依赖**: 不适用
**存储**: 不适用
**测试**: 人工审阅 + Markdown 渲染验证
**目标平台**: 仓库文档（GitHub / GitLab 可渲染）
**项目类型**: 文档翻译
**性能目标**: 不适用
**约束**: 翻译必须与原文含义一致；代码块、命令行、配置项和专有名词保留原文；Markdown 格式完好
**规模/范围**: 10 个文件，约 2000 行英文内容

## 宪法检查

*关卡：Phase 0 研究前必须通过。Phase 1 设计后重新检查。*

### Phase 0 前检查

- ✅ **简洁优先**: 纯翻译任务，不引入新工具或流程。
- ✅ **用户体验至上**: 统一中文消除阅读障碍，直接提升用户体验。
- ✅ **数据完整性不可协商**: 翻译必须与原文含义一致（FR-011），不遗漏不曲解。
- ✅ **测试质量保证**: 人工审阅 + Markdown 渲染验证确保翻译质量。
- ✅ **可观察性与可维护性**: 中文文档降低维护理解成本。

**关卡结论**: 通过，可进入 Phase 0 研究。

### Phase 1 后复检

- ✅ 无技术选型需要，翻译策略已明确。
- ✅ 专有名词处理策略已通过澄清确认（保留英文原文）。
- ✅ 文件清单与翻译范围与规范一致。

**关卡结论**: 通过，可进入 `/speckit.tasks`。

## 项目结构

### 文档（本功能）

```text
specs/003-docs-unify-zh/
├── plan.md              # 本文件
├── research.md          # Phase 0 输出
├── quickstart.md        # Phase 1 输出（验证流程）
└── tasks.md             # /speckit.tasks 命令创建
```

### 源代码（仓库根目录）

本功能不涉及代码变更，仅修改以下文档文件：

```text
README.md                                       # 移除英文段落
docs/
├── api.md                                      # 英→中翻译
└── deployment.md                               # 英→中翻译
frontend/
└── tests/
    └── README.md                               # 英→中翻译
specs/
├── 001-family-tree-saas/
│   └── checklists/
│       └── requirements.md                     # 英→中翻译
└── 002-refine-requirements/
    ├── checklists/
    │   └── requirements.md                     # 英→中翻译
    └── research.md                             # 英文段落→中翻译
.specify/
└── templates/
    ├── agent-file-template.md                  # 英→中翻译
    ├── checklist-template.md                   # 英→中翻译
    └── constitution-template.md                # 英→中翻译
```

**结构决策**: 无代码结构变更，仅修改上述文档文件的内容。

## 复杂度追踪

> 无必须豁免的宪法违例。
