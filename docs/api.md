# API 使用文档

**版本**：v1.0.0
**基础 URL**：`https://api.familytree.com/api/v1`

## 身份认证

所有 API 请求（公开端点除外）均需使用 JWT 令牌在 Authorization 请求头中进行身份认证：

```
Authorization: Bearer <your_access_token>
```

### 令牌刷新

访问令牌在 1 小时后过期。可使用刷新令牌获取新的访问令牌。

**端点**：`POST /auth/refresh`

**请求**：
```json
{
  "refresh_token": "<your_refresh_token>"
}
```

**响应**：
```json
{
  "access_token": "<new_access_token>",
  "refresh_token": "<new_refresh_token>",
  "token_type": "bearer"
}
```

### 获取当前用户

**端点**：`GET /auth/me`

**请求头**：需要身份认证

**响应**：
```json
{
  "id": "<user_id>",
  "username": "<username>",
  "email": "<email>",
  "subscription_tier": "free",
  "created_at": "2024-01-01T00:00:00Z"
}
```

## 族谱

### 族谱列表

**端点**：`GET /family-trees`

**查询参数**：
- `skip`：分页偏移量（默认：0）
- `limit`：分页限制（默认：20）
- `search`：搜索关键词（搜索名称和描述）
- `family_name`：按姓氏筛选
- `privacy_level`：按隐私级别筛选

**响应**：
```json
{
  "data": [
    {
      "id": "<family_tree_id>",
      "name": "张氏族谱",
      "family_name": "张",
      "description": "张氏家族族谱",
      "privacy_level": "private",
      "member_count": 150,
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-01T00:00:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 5,
    "total_pages": 1
  }
}
```

### 创建族谱

**端点**：`POST /family-trees`

**请求头**：需要身份认证

**请求**：
```json
{
  "name": "张氏族谱",
  "family_name": "张",
  "description": "张氏家族族谱",
  "privacy_level": "private"
}
```

**响应**：201 Created
```json
{
  "data": {
    "id": "<new_family_tree_id>",
    "name": "张氏族谱",
    "family_name": "张",
    "description": "张氏家族族谱",
    "privacy_level": "private",
    "member_count": 0,
    "created_at": "2024-01-01T00:00:00Z"
  }
}
```

### 获取族谱

**端点**：`GET /family-trees/{id}`

**请求头**：需要身份认证 + 权限检查

**响应**：200 OK
```json
{
  "data": {
    "id": "<family_tree_id>",
    "name": "张氏族谱",
    "family_name": "张",
    "description": "张氏家族族谱",
    "privacy_level": "private",
    "member_count": 150,
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
  }
}
```

### 更新族谱

**端点**：`PUT /family-trees/{id}`

**请求头**：需要身份认证 + 权限检查（所有者或管理员）

**请求**：
```json
{
  "name": "张氏族谱（更新）",
  "description": "更新的描述",
  "privacy_level": "public"
}
```

**响应**：200 OK
```json
{
  "data": {
    "id": "<family_tree_id>",
    "name": "张氏族谱（更新）",
    "family_name": "张",
    "description": "更新的描述",
    "privacy_level": "public",
    "member_count": 150,
    "updated_at": "2024-01-01T00:00:00Z"
  }
}
```

### 删除族谱

**端点**：`DELETE /family-trees/{id}`

**请求头**：需要身份认证 + 权限检查（仅所有者）

**响应**：200 OK
```json
{
  "data": {
    "message": "Family tree deleted successfully"
  }
}
```

## 成员

### 成员列表

**端点**：`GET /members/family-tree/{family_tree_id}`

**查询参数**：
- `skip`：分页偏移量（默认：0）
- `limit`：分页限制（默认：20）

**请求头**：需要身份认证 + 权限检查（任意角色）

**响应**：
```json
{
  "data": [
    {
      "id": "<member_id>",
      "family_tree_id": "<family_tree_id>",
      "name": "张三",
      "first_name": "三",
      "last_name": "张",
      "gender": "male",
      "birth_date": "1980-01-01T00:00:00Z",
      "generation": 3,
      "nickname": "小三",
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-01T00:00:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 150,
    "total_pages": 8
  }
}
```

### 创建成员

**端点**：`POST /members`

**请求头**：需要身份认证 + 权限检查（编辑者及以上）

**请求**：
```json
{
  "family_tree_id": "<family_tree_id>",
  "name": "张三",
  "last_name": "张",
  "gender": "male",
  "birth_date": "1980-01-01",
  "generation": 3
}
```

**响应**：201 Created
```json
{
  "data": {
    "id": "<new_member_id>",
    "family_tree_id": "<family_tree_id>",
    "name": "张三",
    "first_name": "三",
    "last_name": "张",
    "gender": "male",
    "birth_date": "1980-01-01T00:00:00Z",
    "generation": 3,
    "created_at": "2024-01-01T00:00:00Z"
  }
}
```

### 更新成员

**端点**：`PUT /members/{member_id}`

**请求头**：需要身份认证 + 权限检查（编辑者及以上）

**请求**：
```json
{
  "name": "张四",
  "generation": 4
}
```

**响应**：200 OK
```json
{
  "data": {
    "id": "<member_id>",
    "name": "张四",
    "generation": 4,
    "updated_at": "2024-01-01T00:00:00Z"
  }
}
```

### 删除成员

**端点**：`DELETE /members/{member_id}`

**请求头**：需要身份认证 + 权限检查（管理员及以上）

**响应**：200 OK
```json
{
  "data": {
    "message": "Member deleted successfully"
  }
}
```

## 关系

### 创建关系

**端点**：`POST /members/relationships`

**请求头**：需要身份认证 + 权限检查（编辑者及以上）

**请求**：
```json
{
  "from_member_id": "<parent_member_id>",
  "to_member_id": "<child_member_id>",
  "relationship_type": "parent-child",
  "relationship_details": "父子关系"
}
```

**响应**：201 Created
```json
{
  "data": {
    "id": "<relationship_id>",
    "family_tree_id": "<family_tree_id>",
    "from_member_id": "<parent_member_id>",
    "to_member_id": "<child_member_id>",
    "relationship_type": "parent-child",
    "created_at": "2024-01-01T00:00:00Z"
  }
}
```

## 可视化

### 层级树

**端点**：`GET /family-trees/{id}/visualization/hierarchical`

**查询参数**：
- `root_member_id`：可选的根成员 ID
- `max_depth`：返回的最大深度（默认：5）

**请求头**：需要身份认证 + 权限检查（查看者及以上）

**响应**：
```json
{
  "data": {
    "format": "hierarchical",
    "nodes": [
      {
        "id": "member-1",
        "name": "张三",
        "gender": "male",
        "generation": 1,
        "parent_id": null,
        "children_count": 2
      }
    ],
    "edges": [
      {
        "from": "member-1",
        "to": "member-2",
        "relationship_type": "parent-child"
      }
    ],
    "metadata": {
      "total_nodes": 150,
      "total_edges": 149,
      "max_generation": 5
    }
  }
}
```

### 径向树

**端点**：`GET /family-trees/{id}/visualization/radial`

**查询参数**：与层级树相同

**请求头**：需要身份认证 + 权限检查（查看者及以上）

**响应**：格式与层级树相同，额外包含 `center_node` 字段。

## 导出

### 导出族谱为 PDF

**端点**：`POST /family-trees/{id}/export/pdf`

**请求头**：需要身份认证 + 权限检查（查看者及以上）

**请求**：
```json
{
  "format": "pdf",
  "quality": "standard",
  "include_watermark": true
}
```

**响应**：200 OK（异步任务创建）
```json
{
  "data": {
    "id": "<export_job_id>",
    "status": "pending",
    "progress": 0,
    "created_at": "2024-01-01T00:00:00Z"
  }
}
```

### 获取导出状态

**端点**：`GET /family-trees/{id}/export/status/{export_id}`

**请求头**：需要身份认证

**响应**：
```json
{
  "data": {
    "id": "<export_job_id>",
    "status": "processing",
    "progress": 45,
    "started_at": "2024-01-01T00:05:00Z",
    "file_url": null
  }
}
```

## 加入申请

### 创建加入申请

**端点**：`POST /family-trees/{id}/join-requests`

**请求头**：需要身份认证

**请求**：
```json
{
  "relationship_info": "我是张三的儿子，祖籍河南省",
  "message": "希望加入家族族谱"
}
```

**响应**：201 Created
```json
{
  "data": {
    "id": "<join_request_id>",
    "family_tree_id": "<family_tree_id>",
    "user_id": "<user_id>",
    "relationship_info": "我是张三的儿子...",
    "status": "pending",
    "created_at": "2024-01-01T00:00:00Z"
  }
}
```

### 批准加入申请

**端点**：`PUT /join-requests/{id}/approve`

**请求头**：需要身份认证 + 权限检查（管理员及以上）

**请求**：
```json
{
  "role": "viewer"
}
```

**响应**：200 OK
```json
{
  "data": {
    "id": "<join_request_id>",
    "status": "approved",
    "approved_by": "<admin_id>",
    "approved_at": "2024-01-01T00:00:00Z"
  }
}
```

## 权限

### 获取用户权限

**端点**：`GET /users/{user_id}/permissions`

**查询参数**：
- `family_tree_id`：可选的族谱 ID，用于获取特定族谱的权限

**请求头**：需要身份认证（用户只能查看自己的权限）

**响应**：
```json
{
  "data": {
    "user_id": "<user_id>",
    "family_tree_id": "<family_tree_id>",
    "role": "editor",
    "permissions": [
      "add_member",
      "edit_member",
      "view_history",
      "export"
    ]
  }
}
```

### 检查权限

**端点**：`POST /permissions/check`

**请求头**：需要身份认证

**请求**：
```json
{
  "family_tree_id": "<family_tree_id>",
  "operation": "add_member"
}
```

**响应**：
```json
{
  "data": {
    "user_id": "<user_id>",
    "family_tree_id": "<family_tree_id>",
    "operation": "add_member",
    "has_permission": true
  }
}
```

## 错误响应

所有错误均遵循以下格式：

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human readable error message",
    "category": "VALIDATION | PERMISSION | BUSINESS | SYSTEM",
    "details": {
      "field_errors": {},
      "current_values": {}
    },
    "retryable": false
  }
}
```

### 常见错误码

- `VALIDATION_ERROR`：输入数据无效
- `AUTHENTICATION_ERROR`：令牌无效或已过期
- `PERMISSION_DENIED`：权限不足
- `NOT_FOUND`：资源未找到
- `CONFLICT`：资源冲突（版本不匹配、重复）
- `RATE_LIMIT_EXCEEDED`：请求过于频繁
- `INTERNAL_ERROR`：服务器错误

### 速率限制

当触发速率限制时，响应将包含以下请求头：

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1640995200
Retry-After: 60
```

## 分页

所有列表端点均支持分页：

**查询参数**：
- `skip`：跳过的条目数
- `limit`：每页条目数（最大：100）

**响应**：
```json
{
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 150,
    "total_pages": 8,
    "has_next": true,
    "has_prev": false
  }
}
```

## 健康检查

### 健康状态检查

**端点**：`GET /health`

**身份认证**：无需认证（公开）

**响应**：200 OK
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### 就绪状态检查

**端点**：`GET /health/readiness`

**身份认证**：无需认证（公开）

**响应**：200 OK
```json
{
  "status": "ready",
  "timestamp": "2024-01-01T00:00:00Z",
  "checks": {
    "database": "healthy"
  }
}
```

## SDK 使用

API 提供基于 OpenAPI 规范自动生成的 SDK：

### JavaScript/TypeScript

```bash
npm install @familytree/api-client
```

```typescript
import { FamilyTreeClient } from '@familytree/api-client';

const client = new FamilyTreeClient({
  apiKey: process.env.API_KEY,
  baseUrl: 'https://api.familytree.com/api/v1'
});

// Create family tree
const tree = await client.familyTrees.create({
  name: '张氏族谱',
  familyName: '张',
  privacyLevel: 'private'
});
```

### Python

```bash
pip install familytree-api-client
```

```python
from familytree_api_client import FamilyTreeClient

client = FamilyTreeClient(
    api_key='your-api-key',
    base_url='https://api.familytree.com/api/v1'
)

# Create family tree
tree = client.family_trees.create(
    name='张氏族谱',
    family_name='张',
    privacy_level='private'
)
```

## 速率限制

- **未认证**：每分钟 100 次请求
- **已认证（免费版）**：每分钟 500 次请求
- **已认证（专业版）**：每分钟 2000 次请求
- **已认证（企业版）**：每分钟 5000 次请求

## 最佳实践

1. **始终使用 HTTPS**：所有 API 调用必须使用 HTTPS
2. **妥善处理错误**：重试前务必检查错误响应
3. **使用指数退避**：遇到速率限制时，以递增的延迟进行重试
4. **缓存响应**：列表端点的响应可缓存 5 分钟
5. **验证输入**：发送前务必验证数据
6. **使用分页**：不要一次性请求所有条目
7. **检查权限**：执行操作前确认用户具有所需权限
8. **处理版本冲突**：并发编辑时使用乐观锁

## 技术支持

如需 API 支持或有任何疑问：
- 邮箱：api@familytree.com
- 文档：https://docs.familytree.com
- 状态页：https://status.familytree.com
