import apiClient from "./api";

interface FamilyTree {
  id: string;
  name: string;
  description: string;
  familyName: string;
  privacyLevel: string;
  memberCount: number;
  createdAt: string;
  updatedAt: string;
}

interface CreateFamilyTreeRequest {
  name: string;
  familyName: string;
  description?: string;
  privacyLevel?: string;
}

interface UpdateFamilyTreeRequest {
  name?: string;
  description?: string;
  familyName?: string;
  privacyLevel?: string;
}

export async function getFamilyTrees() {
  const response = await apiClient.get<FamilyTree[]>("/api/v1/family-trees/");
  return response.data;
}

export async function getFamilyTree(id: string) {
  const response = await apiClient.get<FamilyTree>(`/api/v1/family-trees/${id}`);
  return response.data;
}

export async function createFamilyTree(data: CreateFamilyTreeRequest) {
  const response = await apiClient.post<FamilyTree>("/api/v1/family-trees/", data);
  return response.data;
}

export async function updateFamilyTree(id: string, data: Partial<UpdateFamilyTreeRequest>) {
  const response = await apiClient.put<FamilyTree>(`/api/v1/family-trees/${id}`, data);
  return response.data;
}

export async function deleteFamilyTree(id: string) {
  const response = await apiClient.delete<{ message: string }>(`/api/v1/family-trees/${id}`);
  return response.data;
}
