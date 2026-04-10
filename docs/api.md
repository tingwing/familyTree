# API Usage Documentation

**Version**: v1.0.0
**Base URL**: `https://api.familytree.com/api/v1`

## Authentication

All API requests (except public endpoints) require authentication using JWT tokens in the Authorization header:

```
Authorization: Bearer <your_access_token>
```

### Token Refresh

Access tokens expire after 1 hour. Refresh tokens can be used to get new access tokens.

**Endpoint**: `POST /auth/refresh`

**Request**:
```json
{
  "refresh_token": "<your_refresh_token>"
}
```

**Response**:
```json
{
  "access_token": "<new_access_token>",
  "refresh_token": "<new_refresh_token>",
  "token_type": "bearer"
}
```

### Getting Current User

**Endpoint**: `GET /auth/me`

**Headers**: Requires authentication

**Response**:
```json
{
  "id": "<user_id>",
  "username": "<username>",
  "email": "<email>",
  "subscription_tier": "free",
  "created_at": "2024-01-01T00:00:00Z"
}
```

## Family Trees

### List Family Trees

**Endpoint**: `GET /family-trees`

**Query Parameters**:
- `skip`: Pagination skip (default: 0)
- `limit`: Pagination limit (default: 20)
- `search`: Search query (searches in name and description)
- `family_name`: Filter by family name
- `privacy_level`: Filter by privacy level

**Response**:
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

### Create Family Tree

**Endpoint**: `POST /family-trees`

**Headers**: Requires authentication

**Request**:
```json
{
  "name": "张氏族谱",
  "family_name": "张",
  "description": "张氏家族族谱",
  "privacy_level": "private"
}
```

**Response**: 201 Created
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

### Get Family Tree

**Endpoint**: `GET /family-trees/{id}`

**Headers**: Requires authentication + permission check

**Response**: 200 OK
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

### Update Family Tree

**Endpoint**: `PUT /family-trees/{id}`

**Headers**: Requires authentication + permission check (owner or admin)

**Request**:
```json
{
  "name": "张氏族谱（更新）",
  "description": "更新的描述",
  "privacy_level": "public"
}
```

**Response**: 200 OK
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

### Delete Family Tree

**Endpoint**: `DELETE /family-trees/{id}`

**Headers**: Requires authentication + permission check (owner only)

**Response**: 200 OK
```json
{
  "data": {
    "message": "Family tree deleted successfully"
  }
}
```

## Members

### List Members

**Endpoint**: `GET /members/family-tree/{family_tree_id}`

**Query Parameters**:
- `skip`: Pagination skip (default: 0)
- `limit`: Pagination limit (default: 20)

**Headers**: Requires authentication + permission check (any role)

**Response**:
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

### Create Member

**Endpoint**: `POST /members`

**Headers**: Requires authentication + permission check (editor+)

**Request**:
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

**Response**: 201 Created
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

### Update Member

**Endpoint**: `PUT /members/{member_id}`

**Headers**: Requires authentication + permission check (editor+)

**Request**:
```json
{
  "name": "张四",
  "generation": 4
}
```

**Response**: 200 OK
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

### Delete Member

**Endpoint**: `DELETE /members/{member_id}`

**Headers**: Requires authentication + permission check (admin+)

**Response**: 200 OK
```json
{
  "data": {
    "message": "Member deleted successfully"
  }
}
```

## Relationships

### Create Relationship

**Endpoint**: `POST /members/relationships`

**Headers**: Requires authentication + permission check (editor+)

**Request**:
```json
{
  "from_member_id": "<parent_member_id>",
  "to_member_id": "<child_member_id>",
  "relationship_type": "parent-child",
  "relationship_details": "父子关系"
}
```

**Response**: 201 Created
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

## Visualizations

### Hierarchical Tree

**Endpoint**: `GET /family-trees/{id}/visualization/hierarchical`

**Query Parameters**:
- `root_member_id`: Optional root member ID
- `max_depth`: Maximum depth to return (default: 5)

**Headers**: Requires authentication + permission check (viewer+)

**Response**:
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

### Radial Tree

**Endpoint**: `GET /family-trees/{id}/visualization/radial`

**Query Parameters**: Same as hierarchical

**Headers**: Requires authentication + permission check (viewer+)

**Response**: Same format as hierarchical, with additional `center_node` field.

## Exports

### Export Family Tree to PDF

**Endpoint**: `POST /family-trees/{id}/export/pdf`

**Headers**: Requires authentication + permission check (viewer+)

**Request**:
```json
{
  "format": "pdf",
  "quality": "standard",
  "include_watermark": true
}
```

**Response**: 200 OK (async job creation)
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

### Get Export Status

**Endpoint**: `GET /family-trees/{id}/export/status/{export_id}`

**Headers**: Requires authentication

**Response**:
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

## Join Requests

### Create Join Request

**Endpoint**: `POST /family-trees/{id}/join-requests`

**Headers**: Requires authentication

**Request**:
```json
{
  "relationship_info": "我是张三的儿子，祖籍河南省",
  "message": "希望加入家族族谱"
}
```

**Response**: 201 Created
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

### Approve Join Request

**Endpoint**: `PUT /join-requests/{id}/approve`

**Headers**: Requires authentication + permission check (admin+)

**Request**:
```json
{
  "role": "viewer"
}
```

**Response**: 200 OK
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

## Permissions

### Get User Permissions

**Endpoint**: `GET /users/{user_id}/permissions`

**Query Parameters**:
- `family_tree_id`: Optional family tree ID to get permissions for specific tree

**Headers**: Requires authentication (users can only view their own permissions)

**Response**:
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

### Check Permission

**Endpoint**: `POST /permissions/check`

**Headers**: Requires authentication

**Request**:
```json
{
  "family_tree_id": "<family_tree_id>",
  "operation": "add_member"
}
```

**Response**:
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

## Error Responses

All errors follow this format:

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

### Common Error Codes

- `VALIDATION_ERROR`: Invalid input data
- `AUTHENTICATION_ERROR`: Invalid or expired token
- `PERMISSION_DENIED`: Insufficient permissions
- `NOT_FOUND`: Resource not found
- `CONFLICT`: Resource conflict (version mismatch, duplicate)
- `RATE_LIMIT_EXCEEDED`: Too many requests
- `INTERNAL_ERROR`: Server error

### Rate Limiting

When rate limited, the response includes these headers:

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1640995200
Retry-After: 60
```

## Pagination

All list endpoints support pagination:

**Query Parameters**:
- `skip`: Number of items to skip
- `limit`: Number of items per page (max: 100)

**Response**:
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

## Health Checks

### Health Check

**Endpoint**: `GET /health`

**Authentication**: None (public)

**Response**: 200 OK
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### Readiness Check

**Endpoint**: `GET /health/readiness`

**Authentication**: None (public)

**Response**: 200 OK
```json
{
  "status": "ready",
  "timestamp": "2024-01-01T00:00:00Z",
  "checks": {
    "database": "healthy"
  }
}
```

## SDK Usage

The API provides auto-generated SDKs from OpenAPI spec:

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

## Rate Limits

- **Unauthenticated**: 100 requests per minute
- **Authenticated (Free tier)**: 500 requests per minute
- **Authenticated (Professional tier)**: 2000 requests per minute
- **Authenticated (Enterprise tier)**: 5000 requests per minute

## Best Practices

1. **Always use HTTPS**: All API calls must use HTTPS
2. **Handle errors gracefully**: Always check the error response before retrying
3. **Use exponential backoff**: For rate limits, retry with increasing delays
4. **Cache responses**: Cache list endpoints for 5 minutes
5. **Validate input**: Always validate data before sending
6. **Use pagination**: Don't request all items at once
7. **Check permissions**: Verify user has required permissions before operations
8. **Handle version conflicts**: Use optimistic locking for concurrent edits

## Support

For API support and questions:
- Email: api@familytree.com
- Documentation: https://docs.familytree.com
- Status Page: https://status.familytree.com
