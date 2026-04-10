import { create } from "zustand";

interface UIState {
  // Navigation
  sidebarOpen: boolean;
  setSidebarOpen: (open: boolean) => void;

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
}

export const useUIStore = create<UIState>((set) => ({
  // Navigation
  sidebarOpen: true,
  setSidebarOpen: (open) => set({ sidebarOpen: open }),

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
}));
