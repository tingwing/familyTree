# 快速验证：项目文档统一中文化

本指南用于验证文档翻译完成后的质量。

## 验证步骤

### 1. 检查 README.md

```bash
# 确认无英文版本段落
grep -n "English Version" README.md
# 预期：无输出

# 确认无语言切换链接
grep -n "中文版本.*English" README.md
# 预期：无输出

# 确认徽章仍存在
grep -n "img.shields.io" README.md
# 预期：有多行输出
```

### 2. 检查 docs/ 技术文档

```bash
# 确认无大段英文（排除代码块内的内容）
# api.md：标题和段落应为中文
head -5 docs/api.md
# 预期：中文标题

head -5 docs/deployment.md
# 预期：中文标题
```

### 3. 检查前端测试文档

```bash
head -5 frontend/tests/README.md
# 预期：中文标题
```

### 4. 检查检查清单

```bash
head -5 specs/001-family-tree-saas/checklists/requirements.md
head -5 specs/002-refine-requirements/checklists/requirements.md
# 预期：均为中文标题和内容
```

### 5. 检查模板文件

```bash
head -5 .specify/templates/agent-file-template.md
head -5 .specify/templates/checklist-template.md
head -5 .specify/templates/constitution-template.md
# 预期：均为中文内容
```

### 6. Markdown 渲染验证

在 GitHub 或 GitLab 上浏览所有修改过的文件，确认：
- 标题层级正确渲染
- 代码块语法高亮正常
- 链接可点击
- 表格对齐
- 无格式断裂

## 完成标准

- [ ] README.md 无英文版本段落
- [ ] docs/api.md 全中文
- [ ] docs/deployment.md 全中文
- [ ] frontend/tests/README.md 全中文
- [ ] 两个 checklists/requirements.md 全中文
- [ ] research.md 结构标题为中英文统一
- [ ] 三个 .specify/templates/ 文件全中文
- [ ] 所有 Markdown 文件渲染正常
- [ ] 代码块、命令行、专有名词保留英文原文
