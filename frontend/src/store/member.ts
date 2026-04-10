import { create } from "zustand";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import {
  getMembers,
  getMember,
  createMember,
  updateMember,
  deleteMember,
  getMemberRelationships,
  createRelationship,
  deleteRelationship,
} from "../services/members";

// Types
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

interface CreateMemberInput {
  familyTreeId: string;
  name: string;
  lastName: string;
  gender?: string;
  birthDate?: string;
  generation?: number;
  nickname?: string;
  phone?: string;
  email?: string;
  bio?: string;
}

interface UpdateMemberInput {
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

interface Relationship {
  id: string;
  familyTreeId: string;
  fromMemberId: string;
  toMemberId: string;
  relationshipType: string;
  relationshipDetails?: string;
  isVerified: boolean;
  createdAt: string;
}

interface CreateRelationshipInput {
  familyTreeId: string;
  fromMemberId: string;
  toMemberId: string;
  relationshipType: string;
  relationshipDetails?: string;
}

// Zustand store for member client state
interface MemberState {
  // Selected member
  selectedMemberId: string | null;
  setSelectedMemberId: (id: string | null) => void;

  // Edit mode
  isEditMode: boolean;
  setEditMode: (edit: boolean) => void;

  // Search filter
  searchQuery: string;
  setSearchQuery: (query: string) => void;

  // Generation filter
  generationFilter: number | null;
  setGenerationFilter: (generation: number | null) => void;

  // Reset state
  reset: () => void;
}

export const useMemberStore = create<MemberState>((set) => ({
  selectedMemberId: null,
  setSelectedMemberId: (id) => set({ selectedMemberId: id }),

  isEditMode: false,
  setEditMode: (edit) => set({ isEditMode: edit }),

  searchQuery: "",
  setSearchQuery: (query) => set({ searchQuery: query }),

  generationFilter: null,
  setGenerationFilter: (generation) => set({ generationFilter: generation }),

  reset: () =>
    set({
      selectedMemberId: null,
      isEditMode: false,
      searchQuery: "",
      generationFilter: null,
    }),
}));

// Query keys
export const memberKeys = {
  all: ["members"] as const,
  list: (familyTreeId: string) => ["members", familyTreeId] as const,
  detail: (id: string) => ["member", id] as const,
  relationships: (memberId: string) => ["member-relationships", memberId] as const,
};

// TanStack Query hooks
export function useMembers(familyTreeId: string, skip = 0, limit = 20) {
  return useQuery<FamilyMember[]>({
    queryKey: [...memberKeys.list(familyTreeId), skip, limit],
    queryFn: () => getMembers(familyTreeId, skip, limit),
    enabled: !!familyTreeId,
  });
}

export function useMember(memberId: string) {
  return useQuery<FamilyMember>({
    queryKey: memberKeys.detail(memberId),
    queryFn: () => getMember(memberId),
    enabled: !!memberId,
  });
}

export function useMemberRelationships(memberId: string) {
  return useQuery<Relationship[]>({
    queryKey: memberKeys.relationships(memberId),
    queryFn: () => getMemberRelationships(memberId),
    enabled: !!memberId,
  });
}

// Mutations
export function useCreateMember() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: createMember,
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: memberKeys.list(variables.familyTreeId) });
      queryClient.invalidateQueries({ queryKey: memberKeys.all });
    },
  });
}

export function useUpdateMember() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ memberId, data }: { memberId: string; data: UpdateMemberInput }) =>
      updateMember(memberId, data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: memberKeys.detail(variables.memberId) });
      queryClient.invalidateQueries({ queryKey: memberKeys.all });
    },
  });
}

export function useDeleteMember() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (memberId: string) => deleteMember(memberId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: memberKeys.all });
    },
  });
}

export function useCreateRelationship() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: createRelationship,
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: memberKeys.relationships(variables.fromMemberId) });
      queryClient.invalidateQueries({ queryKey: memberKeys.relationships(variables.toMemberId) });
    },
  });
}

export function useDeleteRelationship() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (relationshipId: string) => deleteRelationship(relationshipId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: memberKeys.relationships });
    },
  });
}
