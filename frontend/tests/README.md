# 前端测试

本目录包含 FamilyTree 前端应用程序的所有测试。

## 测试结构

```
tests/
├── unit/           # Unit tests for individual functions and components
│   ├── auth.test.ts
│   ├── family_trees.test.ts
│   ├── store.test.ts
│   └── validation.test.ts
├── integration/      # Integration tests for component interactions
├── e2e/            # End-to-end tests for user journeys
├── setup.ts         # Global test setup and mocks
└── vitest.config.ts  # Vitest configuration
```

## 运行测试

### 运行所有测试
```bash
npm test
```

### 以监视模式运行测试
```bash
npm run test:ui
```

### 运行测试并生成覆盖率报告
```bash
npm run test:coverage
```

### 运行指定测试文件
```bash
npm test auth.test.ts
```

### 运行指定测试套件
```bash
npm test --grep "Authentication"
npm test --grep "Validation"
```

## 测试覆盖率

覆盖率报告生成在 `coverage/` 目录中：

- **HTML 报告**：`coverage/index.html` — 在浏览器中打开以查看交互式报告
- **JSON 报告**：`coverage/coverage-final.json` — 用于 CI/CD 集成
- **文本报告**：`coverage/lcov-report/index.txt` — 用于终端查看

### 覆盖率阈值

强制执行以下覆盖率阈值：

- **行覆盖率**：70%
- **函数覆盖率**：70%
- **分支覆盖率**：70%
- **语句覆盖率**：70%

如果覆盖率低于这些阈值，测试运行将失败。

## 编写测试

### 单元测试

单元测试以隔离方式测试单个函数、服务和组件。

**最佳实践**：
- 每次只测试一件事
- 使用描述性的测试名称
- 遵循 Arrange-Act-Assert（AAA）模式
- 模拟外部依赖
- 同时测试成功和失败的情况
- 测试边界情况

**示例**：
```typescript
describe('MyFunction', () => {
  it('should return true for valid input', () => {
    const result = myFunction('valid-input');
    expect(result).toBe(true);
  });

  it('should return false for invalid input', () => {
    const result = myFunction('invalid-input');
    expect(result).toBe(false);
  });
});
```

### 集成测试

集成测试用于测试组件和服务之间的交互。

**关注领域**：
- 组件与服务的集成
- 无需整页刷新的用户流程
- 状态管理集成

### 端到端测试

端到端测试模拟用户在应用程序中的真实操作流程。

**最佳实践**：
- 测试关键用户路径
- 使用真实的测试数据
- 在不同视口尺寸下测试
- 测试错误场景

## 调试测试

### 调试单个测试
```bash
npm test auth.test.ts -- --inspect-brk
```

### 调试所有测试
```bash
npm test -- --inspect-brk
```

### 以调试模式运行测试
```bash
npm run test:ui
```

## CI/CD 集成

测试已与 CI/CD 流水线集成：

```yaml
# .gitlab-ci.yml
test:frontend:
  script:
    - cd frontend
    - npm ci
    - npm run test:coverage
  coverage: '/^Lines\s*:\s*(\d+\.\d+)%/'
  artifacts:
    paths:
      - frontend/coverage/
```

## 常见问题

### 找不到测试

如果测试未被找到，请确保：
1. 测试文件使用 `.test.ts` 或 `.test.tsx` 后缀
2. 测试位于 `tests/` 目录中
3. `vitest.config.ts` 已正确配置

### 测试失败

测试失败的常见原因：
1. **Mock 未配置**：确保在 `setup.ts` 中设置了 mock
2. **Async/await 问题**：检查是否正确使用了 async/await
3. **时序问题**：在基于定时器的测试中使用 `vi.advanceTimersByTime()`
4. **导入问题**：检查导入路径是否正确

### 覆盖率过低

提高覆盖率的方法：
1. 为未覆盖的代码行添加测试
2. 测试边界情况
3. 添加错误处理测试
4. 同时测试正向和负向情况

## 测试数据

测试数据组织在 `tests/__mocks__/` 目录中：

```
tests/__mocks__/
├── authData.ts      # Mock authentication data
├── familyTreeData.ts # Mock family tree data
└── apiResponses.ts  # Mock API responses
```

使用模拟数据来确保测试是确定性的，不依赖外部 API。

## 最佳实践

### 1. 测试独立性
每个测试应当独立，不依赖其他测试的状态。

### 2. 清理状态
在每个测试之后使用 `afterEach` 或 `cleanup()` 清理状态。

### 3. 描述性命名
使用清晰、描述性的测试名称来说明正在测试的内容。

### 4. AAA 模式
遵循 Arrange-Act-Assert 模式以提高清晰度：
- **Arrange**：设置测试数据和 mock
- **Act**：执行函数/组件
- **Assert**：验证结果

### 5. 测试边界
在有效输入的边界和边界情况处进行测试。

### 6. 模拟外部依赖
始终模拟外部依赖（API 调用、localStorage 等）。

## 持续改进

定期审查和更新测试以：
- 修复不稳定的测试
- 为新功能添加测试
- 在需求变更时更新测试
- 保持较高的覆盖率（> 70%）
