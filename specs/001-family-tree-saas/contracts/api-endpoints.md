# API 端点契约：多家族族谱 SaaS 平台

**日期**: 2026-04-10 | **版本**: v1.0 | **Base URL**: `/api/v1`

## API 设计原则

### 宪法对齐
- ✅ **简洁性优先**: API 设计简洁直观，避免过度抽象
- ✅ **可观察性**: 所有响应包含时间戳，错误日志包含充分上下文
- ✅ **数据完整性**: 关系验证在 API 层和业务逻辑层双重保障

### RESTful 规范
- 使用标准 HTTP 方法（GET/POST/PUT/DELETE）
- 资源导向的 URL 设计
- 统一的响应格式
- 适当的 HTTP 状态码
- 分页和过滤参数标准化

### 认证和授权
- 使用 JWT Bearer Token 认证
- 基于角色的访问控制（RBAC）
- 敏感操作需要特定角色权限

## 统一响应格式

### 成功响应

```json
{
  "data": {},
  "message": "操作成功",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

### 错误响应（增强版）

```json
{
  "error": {
    "code": "ERROR_CODE",
    "category": "VALIDATION|PERMISSION|BUSINESS|SYSTEM",  // 新增：错误分类
    "message": "错误描述",
    "details": {
      "reason": "具体原因",  // 详细说明
      "suggestion": "解决建议",  // 可操作建议
      "field_errors": {},  // 字段级别错误
      "current_values": {}  // 当前值（用于冲突场景）
    },
    "retryable": false,  // 新增：是否可重试
    "support_id": "ERR-001",  // 新增：支持ID
    "timestamp": "2026-04-10T12:00:00Z",
    "request_id": "uuid-here"
  }
}
```

### 列表响应（分页 - 增强版）

```json
{
  "data": [],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 100,
    "total_pages": 5,
    // 新增字段
    "has_next": true,
    "has_prev": false,
    "_links": {
      "first": "/api/v1/family-trees?page=1&page_size=20",
      "last": "/api/v1/family-trees?page=5&page_size=20",
      "next": "/api/v1/family-trees?page=2&page_size=20",
      "prev": null
    }
  },
  "message": "操作成功",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

## HTTP 状态码

| 状态码 | 含义 | 使用场景 |
|--------|------|----------|
| 200 OK | 请求成功 | GET/PUT/PATCH 成功 |
| 201 Created | 资源创建成功 | POST 创建资源 |
| 204 No Content | 成功无返回内容 | DELETE 成功 |
| 400 Bad Request | 请求参数错误 | 验证失败 |
| 401 Unauthorized | 未认证 | 缺少或无效 Token |
| 403 Forbidden | 无权限 | 角色权限不足 |
| 404 Not Found | 资源不存在 | URL 或 ID 错误 |
| 409 Conflict | 冲突 | 数据冲突（如关系验证失败） |
| 422 Unprocessable Entity | 业务逻辑错误 | 业务规则违反 |
| 429 Too Many Requests | 速率限制 | 超过 API 调用限制 |
| 500 Internal Server Error | 服务器错误 | 未知错误 |

## 认证 API

### POST /auth/register

**描述**: 用户注册

**请求头**:
```
Content-Type: application/json
```

**请求体**:
```json
{
  "email": "user@example.com",
  "password": "Password123",
  "name": "张三",
  "phone": "13800138000"
}
```

**成功响应** (201):
```json
{
  "data": {
    "user": {
      "id": "uuid-here",
      "email": "user@example.com",
      "name": "张三",
      "subscription_tier": "free",
      "created_at": "2026-04-10T12:00:00Z"
    },
    "access_token": "jwt-token-here",
    "refresh_token": "refresh-token-here"
  },
  "message": "注册成功",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

**错误响应** (400):
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "验证失败",
    "details": {
      "email": ["邮箱格式无效"],
      "password": ["密码强度不足"]
    },
    "timestamp": "2026-04-10T12:00:00Z",
    "request_id": "uuid-here"
  }
}
```

### POST /auth/login

**描述**: 用户登录

**请求头**:
```
Content-Type: application/json
```

**请求体**:
```json
{
  "email": "user@example.com",
  "password": "Password123"
}
```

**成功响应** (200):
```json
{
  "data": {
    "user": {
      "id": "uuid-here",
      "email": "user@example.com",
      "name": "张三",
      "subscription_tier": "free",
      "last_login_at": "2026-04-10T12:00:00Z"
    },
    "access_token": "jwt-token-here",
    "refresh_token": "refresh-token-here"
  },
  "message": "登录成功",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

### POST /auth/refresh

**描述**: 刷新访问令牌

**请求头**:
```
Content-Type: application/json
Authorization: Bearer <refresh_token>
```

**成功响应** (200):
```json
{
  "data": {
    "access_token": "new-jwt-token-here"
  },
  "message": "令牌刷新成功",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

### POST /auth/logout

**描述**: 用户登出

**请求头**:
```
Authorization: Bearer <access_token>
```

**成功响应** (200):
```json
{
  "message": "登出成功",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

## 族谱 API

### GET /family-trees

**描述**: 获取用户可访问的族谱列表

**请求头**:
```
Authorization: Bearer <access_token>
```

**查询参数**:
- `page`: 页码（默认 1）
- `page_size`: 每页数量（默认 20，最大 100）
- `search`: 搜索关键词（名称、姓氏、地点）

**成功响应** (200):
```json
{
  "data": [
    {
      "id": "uuid-here",
      "name": "张家族谱",
      "family_name": "张",
      "location": "江苏省苏州市",
      "owner": {
        "id": "uuid-here",
        "name": "张三"
      },
      "member_count": 150,
      "role": "family_head",
      "created_at": "2026-04-10T12:00:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 5,
    "total_pages": 1
  },
  "message": "操作成功",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

### POST /family-trees

**描述**: 创建新族谱

**请求头**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**请求体**:
```json
{
  "name": "张家族谱",
  "family_name": "张",
  "location": "江苏省苏州市",
  "description": "张家分支族谱",
  "hall_name": "百忍堂",
  "origin": "河南省",
  "settings": {
    "privacy": "private",
    "default_view": "hierarchical"
  }
}
```

**成功响应** (201):
```json
{
  "data": {
    "id": "uuid-here",
    "name": "张家族谱",
    "family_name": "张",
    "location": "江苏省苏州市",
    "owner_id": "uuid-here",
    "created_at": "2026-04-10T12:00:00Z"
  },
  "message": "族谱创建成功",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

### GET /family-trees/{id}

**描述**: 获取族谱详情

**请求头**:
```
Authorization: Bearer <access_token>
```

**成功响应** (200):
```json
{
  "data": {
    "id": "uuid-here",
    "name": "张家族谱",
    "family_name": "张",
    "location": "江苏省苏州市",
    "description": "张家分支族谱",
    "hall_name": "百忍堂",
    "origin": "河南省",
    "migration_history": [
      {
        "from": "河南省",
        "to": "江苏省",
        "date": "1850",
        "reason": "躲避战乱"
      }
    ],
    "family_motto": "百忍家风，孝悌传家",
    "family_rules": "尊老爱幼，和睦相处",
    "member_count": 150,
    "generation_count": 8,
    "owner": {
      "id": "uuid-here",
      "name": "张三"
    },
    "role": "family_head",
    "created_at": "2026-04-10T12:00:00Z",
    "updated_at": "2026-04-10T12:00:00Z"
  },
  "message": "操作成功",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

### PUT /family-trees/{id}

**描述**: 更新族谱信息

**权限**: family_head, super_admin

**请求头**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**请求体**:
```json
{
  "name": "张家族谱（更新）",
  "location": "江苏省苏州市",
  "description": "更新后的描述"
}
```

**成功响应** (200):
```json
{
  "data": {
    "id": "uuid-here",
    "name": "张家族谱（更新）",
    "location": "江苏省苏州市",
    "description": "更新后的描述",
    "updated_at": "2026-04-10T12:00:00Z"
  },
  "message": "族谱更新成功",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

### DELETE /family-trees/{id}

**描述**: 删除族谱

**权限**: super_admin

**请求头**:
```
Authorization: Bearer <access_token>
```

**成功响应** (204):
```
(无响应体)
```

## 族谱成员 API

### GET /family-trees/{id}/members

**描述**: 获取族谱成员列表

**请求头**:
```
Authorization: Bearer <access_token>
```

**查询参数**:
- `page`: 页码（默认 1）
- `page_size`: 每页数量（默认 20，最大 100）
- `search`: 搜索关键词（姓名、传记）
- `generation`: 辈分筛选
- `sort_by`: 排序字段（name/generation/birth_date）
- `sort_order`: 排序方向（asc/desc）

**成功响应** (200):
```json
{
  "data": [
    {
      "id": "uuid-here",
      "name": "张三",
      "gender": "male",
      "birth_date": "1950-01-01",
      "death_date": null,
      "generation": 5,
      "biography": "张家第五代传人",
      "title": "教授",
      "burial_location": "苏州市公墓",
      "photo_url": "https://example.com/photo.jpg",
      "created_at": "2026-04-10T12:00:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 150,
    "total_pages": 8
  },
  "message": "操作成功",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

### POST /family-trees/{id}/members

**描述**: 添加族谱成员

**权限**: family_head, genealogy_editor

**请求头**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**请求体**:
```json
{
  "name": "张四",
  "gender": "male",
  "birth_date": "1980-05-15",
  "death_date": null,
  "generation": 6,
  "biography": "张家第六代",
  "title": "工程师",
  "burial_location": null,
  "photo_url": null,
  "notes": null
}
```

**成功响应** (201):
```json
{
  "data": {
    "id": "uuid-here",
    "name": "张四",
    "gender": "male",
    "birth_date": "1980-05-15",
    "generation": 6,
    "version": 1,  // 新增：版本号，用于并发控制
    "created_at": "2026-04-10T12:00:00Z"
  },
  "message": "成员添加成功",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

**错误响应** (409 - 关系验证失败):
```json
{
  "error": {
    "code": "RELATIONSHIP_VALIDATION_ERROR",
    "message": "关系验证失败",
    "details": {
      "reason": "出生日期早于父节点出生日期",
      "suggestion": "请检查出生日期或选择正确的父节点"
    },
    "timestamp": "2026-04-10T12:00:00Z",
    "request_id": "uuid-here"
  }
}
```

### GET /family-trees/{id}/members/{member_id}

**描述**: 获取成员详情

**请求头**:
```
Authorization: Bearer <access_token>
```

**成功响应** (200):
```json
{
  "data": {
    "id": "uuid-here",
    "name": "张四",
    "gender": "male",
    "birth_date": "1980-05-15",
    "death_date": null,
    "generation": 6,
    "biography": "张家第六代",
    "title": "工程师",
    "burial_location": null,
    "photo_url": null,
    "notes": null,
    "relationships": [
      {
        "id": "uuid-here",
        "type": "parent",
        "related_member": {
          "id": "uuid-here",
          "name": "张三"
        },
        "start_date": null,
        "end_date": null
      }
    ],
    "created_at": "2026-04-10T12:00:00Z",
    "updated_at": "2026-04-10T12:00:00Z"
  },
  "message": "操作成功",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

### PUT /family-trees/{id}/members/{member_id}

**描述**: 更新成员信息

**权限**: family_head, genealogy_editor

**请求头**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**请求体**:
```json
{
  "name": "张四（更新）",
  "birth_date": "1980-05-15",
  "biography": "张家第六代，优秀工程师"
}
```

**成功响应** (200):
```json
{
  "data": {
    "id": "uuid-here",
    "name": "张四（更新）",
    "birth_date": "1980-05-15",
    "biography": "张家第六代，优秀工程师",
    "updated_at": "2026-04-10T12:00:00Z"
  },
  "message": "成员更新成功",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

### DELETE /family-trees/{id}/members/{member_id}

**描述**: 删除成员（需要乐观锁检查）

**权限**: family_head

**请求头**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**请求体**（并发控制）:
```json
{
  "version": 5  // 版本号，用于乐观锁检查
}
```

**成功响应** (204):
```
(无响应体)
```

**错误响应** (409 - 版本冲突):
```json
{
  "error": {
    "code": "VERSION_CONFLICT",
    "category": "BUSINESS",
    "message": "数据已被其他用户修改",
    "details": {
      "current_version": 6,
      "conflicting_fields": ["name", "biography"],
      "current_values": {
        "name": "张四（已修改）",
        "biography": "最新传记内容"
      },
      "suggestion": "请刷新数据后重试，或选择合并更改"
    },
    "retryable": false,
    "support_id": "ERR-001",
    "timestamp": "2026-04-10T12:00:00Z",
    "request_id": "uuid-here"
  }
}
```

### POST /family-trees/{id}/members/{member_id}/relationships

**描述**: 添加成员关系

**权限**: family_head, genealogy_editor

**请求头**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**请求体**:
```json
{
  "to_member_id": "uuid-here",
  "relationship_type": "parent",
  "start_date": null,
  "notes": null
}
```

**成功响应** (201):
```json
{
  "data": {
    "id": "uuid-here",
    "from_member_id": "uuid-here",
    "to_member_id": "uuid-here",
    "relationship_type": "parent",
    "created_at": "2026-04-10T12:00:00Z"
  },
  "message": "关系添加成功",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

### DELETE /family-trees/{id}/relationships/{relationship_id}

**描述**: 删除成员关系

**权限**: family_head

**请求头**:
```
Authorization: Bearer <access_token>
```

**成功响应** (204):
```
(无响应体)
```

### POST /family-trees/{id}/members/batch

**描述**: 批量添加族谱成员（减少网络往返）

**权限**: family_head, genealogy_editor

**请求头**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**请求体**:
```json
{
  "members": [
    {
      "name": "张三",
      "gender": "male",
      "birth_date": "1950-01-01",
      "generation": 5,
      "biography": "张家第五代"
    },
    {
      "name": "李四",
      "gender": "male",
      "birth_date": "1952-03-15",
      "generation": 5,
      "biography": "李家第五代"
    }
  ],
  "strategy": "continue_on_error"  // 失败策略：continue_on_error（继续） 或 abort_all（全部回滚）
}
```

**成功响应** (201):
```json
{
  "data": {
    "total_count": 2,
    "success_count": 1,
    "failed_count": 1,
    "results": [
      {
        "index": 0,
        "status": "success",
        "data": {
          "id": "uuid-here",
          "name": "张三",
          "version": 1
        }
      },
      {
        "index": 1,
        "status": "failed",
        "error": {
          "code": "RELATIONSHIP_VALIDATION_ERROR",
          "message": "关系验证失败",
          "details": {
            "reason": "出生日期早于父节点出生日期",
            "suggestion": "请检查出生日期或选择正确的父节点"
          }
        }
      }
    ]
  },
  "message": "批量操作完成，1个成功，1个失败",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

**性能考虑**:
- 单次批量操作建议最多 100 个成员
- 超过 100 个成员建议分批提交
- 服务器端异步处理，返回任务ID供查询

### POST /family-trees/{id}/relationships/batch

**描述**: 批量添加成员关系

**权限**: family_head, genealogy_editor

**请求头**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**请求体**:
```json
{
  "relationships": [
    {
      "from_member_id": "uuid-1",
      "to_member_id": "uuid-2",
      "relationship_type": "parent"
    },
    {
      "from_member_id": "uuid-3",
      "to_member_id": "uuid-4",
      "relationship_type": "spouse"
    }
  ]
}
```

**成功响应** (201):
```json
{
  "data": {
    "total_count": 2,
    "success_count": 2,
    "failed_count": 0,
    "results": [
      {"index": 0, "status": "success", "data": {...}},
      {"index": 1, "status": "success", "data": {...}}
    ]
  },
  "message": "批量关系添加成功",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

## 加入请求 API

### POST /family-trees/{id}/join-requests

**描述**: 请求加入族谱

**请求头**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**请求体**:
```json
{
  "relationship_to_existing_member": "我是张三的儿子",
  "request_message": "希望能加入族谱"
}
```

**成功响应** (201):
```json
{
  "data": {
    "id": "uuid-here",
    "family_tree_id": "uuid-here",
    "user_id": "uuid-here",
    "relationship_to_existing_member": "我是张三的儿子",
    "request_message": "希望能加入族谱",
    "status": "pending",
    "created_at": "2026-04-10T12:00:00Z"
  },
  "message": "加入请求已提交，等待审核",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

### GET /family-trees/{id}/join-requests

**描述**: 获取族谱加入请求列表

**权限**: family_head, super_admin

**请求头**:
```
Authorization: Bearer <access_token>
```

**查询参数**:
- `status`: 状态筛选（pending/approved/rejected）
- `page`: 页码（默认 1）
- `page_size`: 每页数量（默认 20）

**成功响应** (200):
```json
{
  "data": [
    {
      "id": "uuid-here",
      "user": {
        "id": "uuid-here",
        "name": "李四",
        "email": "lisi@example.com"
      },
      "relationship_to_existing_member": "我是张三的儿子",
      "request_message": "希望能加入族谱",
      "status": "pending",
      "created_at": "2026-04-10T12:00:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 3,
    "total_pages": 1
  },
  "message": "操作成功",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

### PUT /family-trees/{id}/join-requests/{request_id}/approve

**描述**: 批准加入请求

**权限**: family_head, super_admin

**请求头**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**请求体**:
```json
{
  "role": "member"
}
```

**成功响应** (200):
```json
{
  "data": {
    "id": "uuid-here",
    "status": "approved",
    "role": "member",
    "reviewed_at": "2026-04-10T12:00:00Z"
  },
  "message": "加入请求已批准",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

### PUT /family-trees/{id}/join-requests/{request_id}/reject

**描述**: 拒绝加入请求

**权限**: family_head, super_admin

**请求头**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**请求体**:
```json
{
  "rejection_reason": "无法核实家族关系"
}
```

**成功响应** (200):
```json
{
  "data": {
    "id": "uuid-here",
    "status": "rejected",
    "rejection_reason": "无法核实家族关系",
    "reviewed_at": "2026-04-10T12:00:00Z"
  },
  "message": "加入请求已拒绝",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

## 导出 API

### POST /family-trees/{id}/exports

**描述**: 创建导出任务

**权限**: family_head

**请求头**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**请求体**:
```json
{
  "export_type": "pdf",
  "scope": "full"
}
```

**成功响应** (201):
```json
{
  "data": {
    "id": "uuid-here",
    "export_type": "pdf",
    "scope": "full",
    "status": "pending",
    "created_at": "2026-04-10T12:00:00Z"
  },
  "message": "导出任务已创建",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

### GET /family-trees/{id}/exports/{export_id}

**描述**: 获取导出任务状态

**请求头**:
```
Authorization: Bearer <access_token>
```

**成功响应** (200):
```json
{
  "data": {
    "id": "uuid-here",
    "export_type": "pdf",
    "scope": "full",
    "status": "completed",
    "file_url": "https://example.com/exports/uuid.pdf",
    "file_size": 5242880,
    "created_at": "2026-04-10T12:00:00Z",
    "started_at": "2026-04-10T12:00:01Z",
    "completed_at": "2026-04-10T12:00:30Z"
  },
  "message": "操作成功",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

### GET /family-trees/{id}/exports

**描述**: 获取族谱导出任务列表

**权限**: family_head

**请求头**:
```
Authorization: Bearer <access_token>
```

**成功响应** (200):
```json
{
  "data": [
    {
      "id": "uuid-here",
      "export_type": "pdf",
      "scope": "full",
      "status": "completed",
      "created_by": {
        "id": "uuid-here",
        "name": "张三"
      },
      "created_at": "2026-04-10T12:00:00Z",
      "completed_at": "2026-04-10T12:00:30Z"
    }
  ],
  "message": "操作成功",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

## 可视化 API

### GET /family-trees/{id}/visualization/{format}

**描述**: 获取族谱可视化数据

**请求头**:
```
Authorization: Bearer <access_token>
```

**路径参数**:
- `format`: 可视化格式（hierarchical/radiation/vertical/horizontal）

**查询参数**:
- `root_member_id`: 根节点成员 ID（可选，默认为最早出生的成员）
- `max_generations`: 最大显示辈分（可选，默认为所有辈分）

**成功响应** (200):
```json
{
  "data": {
    "format": "hierarchical",
    "nodes": [
      {
        "id": "uuid-here",
        "name": "张三",
        "gender": "male",
        "generation": 5,
        "birth_date": "1950-01-01",
        "photo_url": "https://example.com/photo.jpg"
      }
    ],
    "edges": [
      {
        "id": "uuid-here",
        "source": "uuid-here",
        "target": "uuid-here",
        "type": "parent",
        "label": "父子"
      }
    ],
    "metadata": {
      "total_nodes": 150,
      "max_generation": 8,
      "min_generation": 1
    }
  },
  "message": "操作成功",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

## 用户 API

### GET /users/me

**描述**: 获取当前用户信息

**请求头**:
```
Authorization: Bearer <access_token>
```

**成功响应** (200):
```json
{
  "data": {
    "id": "uuid-here",
    "email": "user@example.com",
    "name": "张三",
    "phone": "13800138000",
    "avatar_url": "https://example.com/avatar.jpg",
    "subscription_tier": "professional",
    "subscription_expires_at": "2026-12-31T23:59:59Z",
    "family_trees_count": 5,
    "created_at": "2026-01-01T00:00:00Z",
    "last_login_at": "2026-04-10T12:00:00Z"
  },
  "message": "操作成功",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

### PUT /users/me

**描述**: 更新当前用户信息

**请求头**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**请求体**:
```json
{
  "name": "张三（更新）",
  "phone": "13800138001",
  "avatar_url": "https://example.com/new-avatar.jpg"
}
```

**成功响应** (200):
```json
{
  "data": {
    "id": "uuid-here",
    "name": "张三（更新）",
    "phone": "13800138001",
    "avatar_url": "https://example.com/new-avatar.jpg",
    "updated_at": "2026-04-10T12:00:00Z"
  },
  "message": "用户信息更新成功",
  "timestamp": "2026-04-10T12:00:00Z",
  "request_id": "uuid-here"
}
```

## 健康检查 API

### GET /health

**描述**: 健康检查

**成功响应** (200):
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2026-04-10T12:00:00Z",
  "checks": {
    "database": "healthy",
    "redis": "healthy"
  }
}
```

## 错误代码

| 错误代码 | HTTP 状态 | 描述 |
|----------|-----------|------|
| VALIDATION_ERROR | 400 | 请求参数验证失败 |
| AUTHENTICATION_ERROR | 401 | 认证失败 |
| AUTHORIZATION_ERROR | 403 | 权限不足 |
| NOT_FOUND | 404 | 资源不存在 |
| CONFLICT | 409 | 数据冲突（如关系验证失败） |
| BUSINESS_RULE_ERROR | 422 | 业务规则违反 |
| RATE_LIMIT_EXCEEDED | 429 | 超过速率限制 |
| INTERNAL_SERVER_ERROR | 500 | 服务器内部错误 |

## API 版本控制

- 使用 URL 路径版本控制：`/api/v1/`
- 新版本通过增加版本号实现：`/api/v2/`
- 弃用 API 至少保留 3 个月

## 速率限制

| 层级 | 请求限制 | 时间窗口 |
|------|----------|----------|
| Free | 100 | 1 小时 |
| Professional | 1000 | 1 小时 |
| Enterprise | 10000 | 1 小时 |

响应头：
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1615420000
```

## 请求 ID

每个请求都会生成唯一的请求 ID（UUID），用于日志追踪和调试。

响应头：
```
X-Request-ID: uuid-here
```

## 下一步

1. ✅ API 端点契约定义完成
2. ⏭️ 使用 OpenAPI/Swagger 生成 API 文档
3. ⏭️ 后端开发参考此契约实现 API
4. ⏭️ 前端开发参考此契约集成 API
5. ⏭️ Phase 2：任务分解（`tasks.md`，通过 `/speckit.tasks`）
