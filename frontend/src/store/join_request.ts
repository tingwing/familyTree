import { create } from "zustand";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import {
  getJoinRequests,
  getJoinRequest,
  createJoinRequest,
  approveJoinRequest,
  rejectJoinRequest,
  cancelJoinRequest,
} from "../services/join_requests";
import type { JoinRequest, CreateJoinRequestInput, ApproveJoinRequestInput, RejectJoinRequestInput } from "../services/join_requests";

// Zustand store for join request client state
interface JoinRequestState {
  // Selected join request
  selectedJoinRequestId: string | null;
  setSelectedJoinRequestId: (id: string | null) => void;

  // Filter state
  statusFilter: string | null;
  setStatusFilter: (status: string | null) => void;

  // Modal states
  approveModalOpen: boolean;
  setApproveModalOpen: (open: boolean) => void;

  rejectModalOpen: boolean;
  setRejectModalOpen: (open: boolean) => void;

  // Pending approval count
  pendingCount: number;
  setPendingCount: (count: number) => void;

  // Reset state
  reset: () => void;
}

export const useJoinRequestStore = create<JoinRequestState>((set) => ({
  selectedJoinRequestId: null,
  setSelectedJoinRequestId: (id) => set({ selectedJoinRequestId: id }),

  statusFilter: null,
  setStatusFilter: (status) => set({ statusFilter: status }),

  approveModalOpen: false,
  setApproveModalOpen: (open) => set({ approveModalOpen: open }),

  rejectModalOpen: false,
  setRejectModalOpen: (open) => set({ rejectModalOpen: open }),

  pendingCount: 0,
  setPendingCount: (count) => set({ pendingCount: count }),

  reset: () =>
    set({
      selectedJoinRequestId: null,
      statusFilter: null,
      approveModalOpen: false,
      rejectModalOpen: false,
      pendingCount: 0,
    }),
}));

// Query keys
export const joinRequestKeys = {
  all: ["join-requests"] as const,
  detail: (id: string) => ["join-request", id] as const,
  familyTree: (familyTreeId: string) => ["join-requests", "family-tree", familyTreeId] as const,
  status: (status: string) => ["join-requests", "status", status] as const,
};

// TanStack Query hooks
export function useJoinRequests(params?: {
  familyTreeId?: string;
  status?: string;
  skip?: number;
  limit?: number;
}) {
  return useQuery<JoinRequest[]>({
    queryKey: joinRequestKeys.all,
    queryFn: () => getJoinRequests(params),
  });
}

export function useJoinRequest(requestId: string) {
  return useQuery<JoinRequest>({
    queryKey: joinRequestKeys.detail(requestId),
    queryFn: () => getJoinRequest(requestId),
    enabled: !!requestId,
  });
}

export function useFamilyTreeJoinRequests(familyTreeId: string, status?: string) {
  return useQuery<JoinRequest[]>({
    queryKey: [...joinRequestKeys.familyTree(familyTreeId), status],
    queryFn: () => getJoinRequests({ familyTreeId, status }),
    enabled: !!familyTreeId,
  });
}

// Mutations
export function useCreateJoinRequest() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: CreateJoinRequestInput) => createJoinRequest(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: joinRequestKeys.all });
    },
  });
}

export function useApproveJoinRequest() {
  const queryClient = useQueryClient();
  const setPendingCount = useJoinRequestStore((state) => state.setPendingCount);

  return useMutation({
    mutationFn: ({ requestId, data }: { requestId: string; data: ApproveJoinRequestInput }) =>
      approveJoinRequest(requestId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: joinRequestKeys.all });
      // Update pending count
      setPendingCount(Math.max(0, useJoinRequestStore.getState().pendingCount - 1));
    },
  });
}

export function useRejectJoinRequest() {
  const queryClient = useQueryClient();
  const setPendingCount = useJoinRequestStore((state) => state.setPendingCount);

  return useMutation({
    mutationFn: ({ requestId, data }: { requestId: string; data?: RejectJoinRequestInput }) =>
      rejectJoinRequest(requestId, data || {}),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: joinRequestKeys.all });
      // Update pending count
      setPendingCount(Math.max(0, useJoinRequestStore.getState().pendingCount - 1));
    },
  });
}

export function useCancelJoinRequest() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (requestId: string) => cancelJoinRequest(requestId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: joinRequestKeys.all });
    },
  });
}
