import apiClient from "./api";

export interface UserRole {
  user_id: string;
  family_tree_id: string;
  role: string;
  permissions: string[];
}

export interface UserPermissionsResponse {
  user_id: string;
  family_tree_id?: string;
  role?: string;
  permissions: string[];
  family_trees?: Array<{
    family_tree_id: string;
    role: string;
    permissions: string[];
  }>;
}

export interface CheckPermissionRequest {
  familyTreeId: string;
  operation: string;
}

export interface CheckPermissionResponse {
  user_id: string;
  family_tree_id: string;
  operation: string;
  has_permission: boolean;
}

export interface AssignRoleRequest {
  role: string;
}

export interface FamilyTreeMember {
  id: string;
  user_id: string;
  family_tree_id: string;
  role: string;
  assigned_by?: string;
  assigned_at: string;
  can_edit: boolean;
  can_delete: boolean;
  can_manage_permissions: boolean;
  can_approve_join_requests: boolean;
  can_export: boolean;
}

export async function getUserPermissions(
  userId: string,
  familyTreeId?: string
): Promise<UserPermissionsResponse> {
  const queryParams = new URLSearchParams();
  if (familyTreeId) queryParams.append("family_tree_id", familyTreeId);

  const queryString = queryParams.toString();
  const url = `/api/v1/users/${userId}/permissions${queryString ? '?' + queryString : ''}`;
  const response = await apiClient.get<UserPermissionsResponse>(url);
  return response.data;
}

export async function checkPermission(
  data: CheckPermissionRequest
): Promise<CheckPermissionResponse> {
  const response = await apiClient.post<CheckPermissionResponse>(
    "/api/v1/permissions/check",
    data
  );
  return response.data;
}

export async function assignUserRole(
  familyTreeId: string,
  userId: string,
  data: AssignRoleRequest
): Promise<FamilyTreeMember> {
  const response = await apiClient.post<FamilyTreeMember>(
    `/api/v1/family-trees/${familyTreeId}/members/${userId}/role`,
    data
  );
  return response.data;
}

export async function revokeUserRole(
  familyTreeId: string,
  userId: string
): Promise<{ message: string }> {
  const response = await apiClient.delete<{ message: string }>(
    `/api/v1/family-trees/${familyTreeId}/members/${userId}/role`
  );
  return response.data;
}

export async function getFamilyTreeMembers(
  familyTreeId: string,
  skip = 0,
  limit = 20
): Promise<FamilyTreeMember[]> {
  const response = await apiClient.get<FamilyTreeMember[]>(
    `/api/v1/family-trees/${familyTreeId}/members?skip=${skip}&limit=${limit}`
  );
  return response.data;
}
