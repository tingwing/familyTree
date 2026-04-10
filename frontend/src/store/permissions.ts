import { create } from "zustand";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import {
  getUserPermissions,
  checkPermission,
  assignUserRole,
  revokeUserRole,
  getFamilyTreeMembers,
} from "../services/permissions";
import type { UserPermissionsResponse, CheckPermissionRequest, AssignRoleRequest, FamilyTreeMember } from "../services/permissions";

// Zustand store for permissions client state
interface PermissionsState {
  // Current user permissions
  currentUserPermissions: Record<string, string[]>; // familyTreeId -> permissions[]
  setCurrentUserPermissions: (permissions: Record<string, string[]>) => void;

  // Selected family tree ID for permission viewing
  selectedFamilyTreeId: string | null;
  setSelectedFamilyTreeId: (id: string | null) => void;

  // Manage members modal state
  manageMembersModalOpen: boolean;
  setManageMembersModalOpen: (open: boolean) => void;

  // Reset state
  reset: () => void;
}

export const usePermissionsStore = create<PermissionsState>((set) => ({
  currentUserPermissions: {},
  setCurrentUserPermissions: (permissions) => set({ currentUserPermissions: permissions }),

  selectedFamilyTreeId: null,
  setSelectedFamilyTreeId: (id) => set({ selectedFamilyTreeId: id }),

  manageMembersModalOpen: false,
  setManageMembersModalOpen: (open) => set({ manageMembersModalOpen: open }),

  reset: () =>
    set({
      currentUserPermissions: {},
      selectedFamilyTreeId: null,
      manageMembersModalOpen: false,
    }),
}));

// Query keys
export const permissionKeys = {
  all: ["permissions"] as const,
  user: (userId: string, familyTreeId?: string) => ["permissions", "user", userId, familyTreeId] as const,
  familyTreeMembers: (familyTreeId: string) => ["permissions", "family-tree-members", familyTreeId] as const,
};

// TanStack Query hooks
export function useUserPermissions(userId: string, familyTreeId?: string) {
  return useQuery<UserPermissionsResponse>({
    queryKey: permissionKeys.user(userId, familyTreeId),
    queryFn: () => getUserPermissions(userId, familyTreeId),
    enabled: !!userId,
  });
}

export function useFamilyTreeMembers(familyTreeId: string, skip = 0, limit = 20) {
  return useQuery<FamilyTreeMember[]>({
    queryKey: [...permissionKeys.familyTreeMembers(familyTreeId), skip, limit],
    queryFn: () => getFamilyTreeMembers(familyTreeId, skip, limit),
    enabled: !!familyTreeId,
  });
}

// Mutations
export function useCheckPermission() {
  return useMutation({
    mutationFn: (data: CheckPermissionRequest) => checkPermission(data),
  });
}

export function useAssignUserRole() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ familyTreeId, userId, data }: { familyTreeId: string; userId: string; data: AssignRoleRequest }) =>
      assignUserRole(familyTreeId, userId, data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: permissionKeys.familyTreeMembers(variables.familyTreeId) });
      queryClient.invalidateQueries({ queryKey: permissionKeys.all });
    },
  });
}

export function useRevokeUserRole() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ familyTreeId, userId }: { familyTreeId: string; userId: string }) =>
      revokeUserRole(familyTreeId, userId),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: permissionKeys.familyTreeMembers(variables.familyTreeId) });
      queryClient.invalidateQueries({ queryKey: permissionKeys.all });
    },
  });
}

// Helper functions
export function hasPermission(
  permissions: Record<string, string[]>,
  familyTreeId: string,
  operation: string
): boolean {
  const treePermissions = permissions[familyTreeId];
  return treePermissions ? treePermissions.includes(operation) : false;
}

export function canEdit(permissions: Record<string, string[]>, familyTreeId: string): boolean {
  return hasPermission(permissions, familyTreeId, "add_member") ||
         hasPermission(permissions, familyTreeId, "edit_member");
}

export function canDelete(permissions: Record<string, string[]>, familyTreeId: string): boolean {
  return hasPermission(permissions, familyTreeId, "delete_member");
}

export function canManagePermissions(permissions: Record<string, string[]>, familyTreeId: string): boolean {
  return hasPermission(permissions, familyTreeId, "manage_permissions");
}

export function canApproveJoinRequests(permissions: Record<string, string[]>, familyTreeId: string): boolean {
  return hasPermission(permissions, familyTreeId, "manage_join_requests");
}
