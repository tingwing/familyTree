import { create } from "zustand";

// Permission roles
export type UserRole = "owner" | "admin" | "editor" | "viewer" | "guest";

// Permissions per role
export const ROLE_PERMISSIONS: Record<UserRole, string[]> = {
  owner: [
    "create_family_tree",
    "edit_family_tree",
    "delete_family_tree",
    "add_member",
    "edit_member",
    "delete_member",
    "add_relationship",
    "edit_relationship",
    "delete_relationship",
    "export",
    "manage_permissions",
    "manage_join_requests",
    "view_history",
    "edit_history",
  ],
  admin: [
    "create_family_tree",
    "edit_family_tree",
    "add_member",
    "edit_member",
    "delete_member",
    "add_relationship",
    "edit_relationship",
    "delete_relationship",
    "export",
    "manage_permissions",
    "manage_join_requests",
    "view_history",
    "edit_history",
  ],
  editor: [
    "add_member",
    "edit_member",
    "delete_member",
    "add_relationship",
    "edit_relationship",
    "delete_relationship",
    "export",
    "view_history",
    "edit_history",
  ],
  viewer: ["view_history", "export"],
  guest: ["view_history"],
};

interface UIState {
  // Navigation
  sidebarOpen: boolean;
  setSidebarOpen: (open: boolean) => void;

  // Side panel visibility
  sidePanelOpen: boolean;
  setSidePanelOpen: (open: boolean) => void;

  // Loading states
  globalLoading: boolean;
  setGlobalLoading: (loading: boolean) => void;

  // Error states
  globalError: string | null;
  setGlobalError: (error: string | null) => void;

  // Modal states
  modalOpen: boolean;
  setModalOpen: (open: boolean) => void;

  // Selected items
  selectedMemberId: string | null;
  selectedFamilyTreeId: string | null;
  setSelectedMemberId: (id: string | null) => void;
  setSelectedFamilyTreeId: (id: string | null) => void;

  // User permissions per family tree
  userRoles: Record<string, UserRole>;
  setUserRole: (familyTreeId: string, role: UserRole) => void;
  removeUserRole: (familyTreeId: string) => void;

  // Check permission
  hasPermission: (familyTreeId: string, permission: string) => boolean;

  // Reset state
  reset: () => void;
}

export const useUIStore = create<UIState>((set, get) => ({
  // Navigation
  sidebarOpen: true,
  setSidebarOpen: (open) => set({ sidebarOpen: open }),

  // Side panel visibility
  sidePanelOpen: false,
  setSidePanelOpen: (open) => set({ sidePanelOpen: open }),

  // Loading states
  globalLoading: false,
  setGlobalLoading: (loading) => set({ globalLoading: loading }),

  // Error states
  globalError: null,
  setGlobalError: (error) => set({ globalError: error }),

  // Modal states
  modalOpen: false,
  setModalOpen: (open) => set({ modalOpen: open }),

  // Selected items
  selectedMemberId: null,
  selectedFamilyTreeId: null,
  setSelectedMemberId: (id) => set({ selectedMemberId: id }),
  setSelectedFamilyTreeId: (id) => set({ selectedFamilyTreeId: id }),

  // User permissions per family tree
  userRoles: {},
  setUserRole: (familyTreeId, role) =>
    set((state) => ({
      userRoles: { ...state.userRoles, [familyTreeId]: role },
    })),
  removeUserRole: (familyTreeId) =>
    set((state) => {
      const newRoles = { ...state.userRoles };
      delete newRoles[familyTreeId];
      return { userRoles: newRoles };
    }),

  // Check permission
  hasPermission: (familyTreeId, permission) => {
    const state = get();
    const role = state.userRoles[familyTreeId];
    if (!role) return false;
    return ROLE_PERMISSIONS[role].includes(permission);
  },

  // Reset state
  reset: () =>
    set({
      sidebarOpen: true,
      sidePanelOpen: false,
      globalLoading: false,
      globalError: null,
      modalOpen: false,
      selectedMemberId: null,
      selectedFamilyTreeId: null,
      userRoles: {},
    }),
}));
