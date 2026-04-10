import apiClient from "./api";

export interface Relationship {
  id: string;
  familyTreeId: string;
  fromMemberId: string;
  toMemberId: string;
  relationshipType: string;
  relationshipDetails?: string;
  isVerified: boolean;
  createdAt: string;
}

export interface CreateRelationshipRequest {
  fromMemberId: string;
  toMemberId: string;
  relationshipType: string;
  relationshipDetails?: string;
}

export async function getRelationships(familyTreeId: string): Promise<Relationship[]> {
  const response = await apiClient.get<Relationship[]>(
    `/api/v1/relationships?family_tree_id=${familyTreeId}`
  );
  return response.data;
}

export async function getRelationship(relationshipId: string): Promise<Relationship> {
  const response = await apiClient.get<Relationship>(
    `/api/v1/relationships/${relationshipId}`
  );
  return response.data;
}

export async function getMemberRelationships(
  memberId: string
): Promise<Relationship[]> {
  const response = await apiClient.get<Relationship[]>(
    `/api/v1/members/${memberId}/relationships`
  );
  return response.data;
}

export async function createRelationship(
  data: CreateRelationshipRequest
): Promise<Relationship> {
  const response = await apiClient.post<Relationship>(
    "/api/v1/members/relationships",
    data
  );
  return response.data;
}

export async function updateRelationship(
  relationshipId: string,
  data: Partial<CreateRelationshipRequest>
): Promise<Relationship> {
  const response = await apiClient.put<Relationship>(
    `/api/v1/relationships/${relationshipId}`,
    data
  );
  return response.data;
}

export async function deleteRelationship(
  relationshipId: string
): Promise<{ message: string }> {
  const response = await apiClient.delete<{ message: string }>(
    `/api/v1/members/relationships/${relationshipId}`
  );
  return response.data;
}

export async function verifyRelationship(
  relationshipId: string
): Promise<Relationship> {
  const response = await apiClient.post<Relationship>(
    `/api/v1/relationships/${relationshipId}/verify`
  );
  return response.data;
}
