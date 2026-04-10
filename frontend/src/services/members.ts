import apiClient from "./api";

interface FamilyMember {
  id: string;
  familyTreeId: string;
  name: string;
  firstName: string;
  lastName: string;
  gender: string;
  birthDate: string;
  generation?: number;
  nickname?: string;
  phone?: string;
  email?: string;
  bio?: string;
  createdAt: string;
  updatedAt: string;
}

interface CreateMemberRequest {
  familyTreeId: string;
  name: string;
  lastName: string;
  gender: string;
  birthDate: string;
  generation?: number;
  nickname?: string;
  phone?: string;
  email?: string;
  bio?: string;
}

interface UpdateMemberRequest {
  name?: string;
  lastName?: string;
  gender?: string;
  birthDate?: string;
  generation?: number;
  nickname?: string;
  phone?: string;
  email?: string;
  bio?: string;
}

interface CreateRelationshipRequest {
  fromMemberId: string;
  toMemberId: string;
  relationshipType: string;
  relationshipDetails?: string;
}

export async function getMembers(familyTreeId: string, skip = 0, limit = 20) {
  const response = await apiClient.get<FamilyMember[]>(
    `/api/v1/members/family-tree/${familyTreeId}?skip=${skip}&limit=${limit}`
  );
  return response.data;
}

export async function getMember(memberId: string) {
  const response = await apiClient.get<FamilyMember>(`/api/v1/members/${memberId}`);
  return response.data;
}

export async function createMember(data: CreateMemberRequest) {
  const response = await apiClient.post<FamilyMember>("/api/v1/members", data);
  return response.data;
}

export async function updateMember(memberId: string, data: UpdateMemberRequest) {
  const response = await apiClient.put<FamilyMember>(`/api/v1/members/${memberId}`, data);
  return response.data;
}

export async function deleteMember(memberId: string) {
  const response = await apiClient.delete<{ message: string }>(`/api/v1/members/${memberId}`);
  return response.data;
}

export async function getMemberRelationships(memberId: string) {
  const response = await apiClient.get<any[]>(
    `/api/v1/members/${memberId}/relationships`
  );
  return response.data;
}

export async function createRelationship(data: CreateRelationshipRequest) {
  const response = await apiClient.post<any>("/api/v1/members/relationships", data);
  return response.data;
}

export async function deleteRelationship(relationshipId: string) {
  const response = await apiClient.delete<{ message: string }>(
    `/api/v1/members/relationships/${relationshipId}`
  );
  return response.data;
}
