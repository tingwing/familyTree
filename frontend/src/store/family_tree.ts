import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

// Types
interface FamilyTree {
  id: string;
  name: string;
  description: string;
  familyName: string;
  privacyLevel: string;
  memberCount: number;
  createdAt: string;
}

interface CreateFamilyTreeInput {
  name: string;
  description?: string;
  familyName: string;
  privacyLevel: string;
}

// Query keys
export const familyTreeKeys = {
  all: ["familyTrees"] as const,
  detail: (id: string) => ["familyTree", id] as const,
};

// Queries
export function useFamilyTrees() {
  return useQuery<FamilyTree[]>({
    queryKey: familyTreeKeys.all,
    queryFn: async () => {
      const response = await fetch("/api/v1/family-trees");
      if (!response.ok) {
        throw new Error("Failed to fetch family trees");
      }
      return response.json();
    },
  });
}

export function useFamilyTree(id: string) {
  return useQuery<FamilyTree>({
    queryKey: familyTreeKeys.detail(id),
    queryFn: async () => {
      const response = await fetch(`/api/v1/family-trees/${id}`);
      if (!response.ok) {
        throw new Error("Failed to fetch family tree");
      }
      return response.json();
    },
    enabled: !!id,
  });
}

// Mutations
export function useCreateFamilyTree() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (input: CreateFamilyTreeInput) => {
      const response = await fetch("/api/v1/family-trees", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(input),
      });

      if (!response.ok) {
        throw new Error("Failed to create family tree");
      }

      return response.json();
    },
    onSuccess: () => {
      // Invalidate family trees list
      queryClient.invalidateQueries({ queryKey: familyTreeKeys.all });
    },
  });
}

export function useUpdateFamilyTree() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({ id, ...data }: CreateFamilyTreeInput & { id: string }) => {
      const response = await fetch(`/api/v1/family-trees/${id}`, {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(data),
      });

      if (!response.ok) {
        throw new Error("Failed to update family tree");
      }

      return response.json();
    },
    onSuccess: (_, variables) => {
      // Invalidate family trees list and specific tree
      queryClient.invalidateQueries({ queryKey: familyTreeKeys.all });
      queryClient.invalidateQueries({ queryKey: familyTreeKeys.detail(variables.id) });
    },
  });
}

export function useDeleteFamilyTree() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (id: string) => {
      const response = await fetch(`/api/v1/family-trees/${id}`, {
        method: "DELETE",
      });

      if (!response.ok) {
        throw new Error("Failed to delete family tree");
      }

      return response.json();
    },
    onSuccess: () => {
      // Invalidate family trees list
      queryClient.invalidateQueries({ queryKey: familyTreeKeys.all });
    },
  });
}
