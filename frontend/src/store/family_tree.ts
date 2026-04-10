import { create } from "zustand";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import {
  getFamilyTrees,
  getFamilyTree,
  createFamilyTree,
  updateFamilyTree,
  deleteFamilyTree,
} from "../services/family_trees";

// Types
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

interface CreateFamilyTreeInput {
  name: string;
  description?: string;
  familyName: string;
  privacyLevel?: string;
}

// Zustand store for client state
interface FamilyTreeState {
  // Current family tree
  currentFamilyTree: FamilyTree | null;
  setCurrentFamilyTree: (tree: FamilyTree | null) => void;

  // Visualization settings
  visualizationFormat: "hierarchical" | "radial" | "vertical" | "horizontal";
  setVisualizationFormat: (format: "hierarchical" | "radial" | "vertical" | "horizontal") => void;

  // Selected root member
  selectedRootMemberId: string | null;
  setSelectedRootMemberId: (id: string | null) => void;

  // Reset state
  reset: () => void;
}

export const useFamilyTreeStore = create<FamilyTreeState>((set) => ({
  currentFamilyTree: null,
  setCurrentFamilyTree: (tree) => set({ currentFamilyTree: tree }),

  visualizationFormat: "hierarchical",
  setVisualizationFormat: (format) => set({ visualizationFormat: format }),

  selectedRootMemberId: null,
  setSelectedRootMemberId: (id) => set({ selectedRootMemberId: id }),

  reset: () =>
    set({
      currentFamilyTree: null,
      visualizationFormat: "hierarchical",
      selectedRootMemberId: null,
    }),
}));

// Query keys
export const familyTreeKeys = {
  all: ["familyTrees"] as const,
  detail: (id: string) => ["familyTree", id] as const,
};

// TanStack Query hooks for server state
export function useFamilyTrees() {
  return useQuery<FamilyTree[]>({
    queryKey: familyTreeKeys.all,
    queryFn: getFamilyTrees,
  });
}

export function useFamilyTree(id: string) {
  return useQuery<FamilyTree>({
    queryKey: familyTreeKeys.detail(id),
    queryFn: () => getFamilyTree(id),
    enabled: !!id,
  });
}

// Mutations
export function useCreateFamilyTree() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: createFamilyTree,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: familyTreeKeys.all });
    },
  });
}

export function useUpdateFamilyTree() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: Partial<CreateFamilyTreeInput> }) =>
      updateFamilyTree(id, data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: familyTreeKeys.all });
      queryClient.invalidateQueries({ queryKey: familyTreeKeys.detail(variables.id) });
    },
  });
}

export function useDeleteFamilyTree() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: deleteFamilyTree,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: familyTreeKeys.all });
    },
  });
}
