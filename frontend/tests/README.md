# Frontend Tests

This directory contains all tests for the FamilyTree frontend application.

## Test Structure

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

## Running Tests

### Run All Tests
```bash
npm test
```

### Run Tests in Watch Mode
```bash
npm run test:ui
```

### Run Tests with Coverage
```bash
npm run test:coverage
```

### Run Specific Test File
```bash
npm test auth.test.ts
```

### Run Specific Test Suite
```bash
npm test --grep "Authentication"
npm test --grep "Validation"
```

## Test Coverage

Coverage reports are generated in the `coverage/` directory:

- **HTML Report**: `coverage/index.html` - Open in browser for interactive view
- **JSON Report**: `coverage/coverage-final.json` - For CI/CD integration
- **Text Report**: `coverage/lcov-report/index.txt` - For terminal viewing

### Coverage Thresholds

The following coverage thresholds are enforced:

- **Lines**: 70%
- **Functions**: 70%
- **Branches**: 70%
- **Statements**: 70%

If coverage falls below these thresholds, the test run will fail.

## Writing Tests

### Unit Tests

Unit tests test individual functions, services, and components in isolation.

**Best Practices**:
- Test one thing at a time
- Use descriptive test names
- Arrange-Act-Assert (AAA) pattern
- Mock external dependencies
- Test both success and failure cases
- Test edge cases

**Example**:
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

### Integration Tests

Integration tests test interactions between components and services.

**Focus Areas**:
- Component + Service integration
- User flows without full page reload
- State management integration

### E2E Tests

E2E tests simulate real user journeys through the application.

**Best Practices**:
- Test critical user paths
- Use realistic test data
- Test across different viewports
- Test error scenarios

## Debugging Tests

### Debug a Single Test
```bash
npm test auth.test.ts -- --inspect-brk
```

### Debug All Tests
```bash
npm test -- --inspect-brk
```

### Run Tests in Debug Mode
```bash
npm run test:ui
```

## CI/CD Integration

Tests are integrated with CI/CD pipeline:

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

## Common Issues

### Tests Not Found

If tests are not found, ensure:
1. Test files use `.test.ts` or `.test.tsx` suffix
2. Tests are in the `tests/` directory
3. `vitest.config.ts` is properly configured

### Tests Failing

Common reasons for test failures:
1. **Mock not configured**: Ensure mocks are set up in `setup.ts`
2. **Async/await issues**: Check for proper async/await handling
3. **Timing issues**: Use `vi.advanceTimersByTime()` for timer-based tests
4. **Import issues**: Check for correct import paths

### Coverage Too Low

To improve coverage:
1. Add tests for uncovered lines
2. Test edge cases
3. Add error handling tests
4. Test both positive and negative cases

## Test Data

Test data is organized in `tests/__mocks__/` directory:

```
tests/__mocks__/
├── authData.ts      # Mock authentication data
├── familyTreeData.ts # Mock family tree data
└── apiResponses.ts  # Mock API responses
```

Use mock data to ensure tests are deterministic and don't rely on external APIs.

## Best Practices

### 1. Test Independence
Each test should be independent and not rely on the state of other tests.

### 2. Clear State
Clean up state after each test using `afterEach` or `cleanup()`.

### 3. Descriptive Names
Use clear, descriptive test names that explain what is being tested.

### 4. AAA Pattern
Follow Arrange-Act-Assert pattern for clarity:
- **Arrange**: Setup test data and mocks
- **Act**: Execute the function/component
- **Assert**: Verify the result

### 5. Test Boundaries
Test at the boundaries of valid inputs and edge cases.

### 6. Mock External Dependencies
Always mock external dependencies (API calls, localStorage, etc.).

## Continuous Improvement

Regular review and update tests to:
- Fix flaky tests
- Add tests for new features
- Update tests when requirements change
- Maintain high coverage (> 70%)
