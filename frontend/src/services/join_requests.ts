import apiClient from "./api";

export interface JoinRequest {
  id: string;
  familyTreeId: string;
  userId: string;
  relationshipInfo: string;
  message?: string;
  status: string;
  approvedBy?: string;
  approvedAt?: string;
  rejectionReason?: string;
  createdAt: string;
}

export interface CreateJoinRequestInput {
  familyTreeId: string;
  relationshipInfo: string;
  message?: string;
}

export interface ApproveJoinRequestInput {
  role: string;
}

export interface RejectJoinRequestInput {
  rejectionReason?: string;
}

export async function getJoinRequests(params?: {
  familyTreeId?: string;
  status?: string;
  skip?: number;
  limit?: number;
}): Promise<JoinRequest[]> {
  const queryParams = new URLSearchParams();
  if (params?.familyTreeId) queryParams.append("family_tree_id", params.familyTreeId);
  if (params?.status) queryParams.append("status", params.status);
  if (params?.skip !== undefined) queryParams.append("skip", params.skip.toString());
  if (params?.limit !== undefined) queryParams.append("limit", params.limit.toString());

  const response = await apiClient.get<JoinRequest[]>(
    `/api/v1/join-requests?${queryParams.toString()}`
  );
  return response.data;
}

export async function getJoinRequest(requestId: string): Promise<JoinRequest> {
  const response = await apiClient.get<JoinRequest>(
    `/api/v1/join-requests/${requestId}`
  );
  return response.data;
}

export async function createJoinRequest(
  data: CreateJoinRequestInput
): Promise<JoinRequest> {
  const response = await apiClient.post<JoinRequest>(
    `/api/v1/family-trees/${data.familyTreeId}/join-requests`,
    data
  );
  return response.data;
}

export async function approveJoinRequest(
  requestId: string,
  data: ApproveJoinRequestInput
): Promise<JoinRequest> {
  const response = await apiClient.put<JoinRequest>(
    `/api/v1/join-requests/${requestId}/approve`,
    data
  );
  return response.data;
}

export async function rejectJoinRequest(
  requestId: string,
  data: RejectJoinRequestInput
): Promise<JoinRequest> {
  const response = await apiClient.put<JoinRequest>(
    `/api/v1/join-requests/${requestId}/reject`,
    data
  );
  return response.data;
}

export async function cancelJoinRequest(requestId: string): Promise<{ message: string }> {
  const response = await apiClient.delete<{ message: string }>(
    `/api/v1/join-requests/${requestId}`
  );
  return response.data;
}
