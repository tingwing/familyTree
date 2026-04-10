import { create } from "zustand";
import { useQuery } from "@tanstack/react-query";

// Types
export type VisualizationFormat =
  | "hierarchical"
  | "radial"
  | "vertical"
  | "horizontal";

export interface VisualizationNode {
  id: string;
  name: string;
  gender: string;
  generation: number;
  birthDate?: string;
  deathDate?: string;
  nickname?: string;
  bio?: string;
  photo?: string;
  // Position data
  x?: number;
  y?: number;
  radius?: number;
  angle?: number;
  // Hierarchy data
  parentId?: string;
  children?: string[];
  childrenCount?: number;
}

export interface VisualizationEdge {
  from: string;
  to: string;
  relationshipType: string;
  relationshipDetails?: string;
  isVerified?: boolean;
}

export interface VisualizationData {
  format: VisualizationFormat;
  nodes: VisualizationNode[];
  edges: VisualizationEdge[];
  centerNode?: string;
  generations?: {
    level: number;
    yPosition?: number;
    xPosition?: number;
    members: Array<{
      id: string;
      name: string;
      gender: string;
      x?: number;
      y?: number;
    }>;
  }[];
  metadata?: {
    totalNodes: number;
    totalEdges: number;
    maxGeneration?: number;
    minGeneration?: number;
    maxRadius?: number;
    totalGenerations?: number;
    totalMembers?: number;
  };
}

export interface VisualizationStatistics {
  totalMembers: number;
  totalGenerations: number;
  genderDistribution: {
    male: number;
    female: number;
    other: number;
  };
  generationDistribution: Record<string, number>;
  relationshipTypes: Record<string, number>;
  oldestMember: {
    id: string;
    name: string;
    birthYear: number;
    generation: number;
  };
  youngestMember: {
    id: string;
    name: string;
    birthYear: number;
    generation: number;
  };
}

// Zustand store for visualization client state
interface VisualizationState {
  // Current visualization format
  currentFormat: VisualizationFormat;
  setCurrentFormat: (format: VisualizationFormat) => void;

  // Visualization data
  data: VisualizationData | null;
  setData: (data: VisualizationData | null) => void;

  // Loading state
  isLoading: boolean;
  setIsLoading: (loading: boolean) => void;

  // Error state
  error: string | null;
  setError: (error: string | null) => void;

  // Display settings
  showPhotos: boolean;
  setShowPhotos: (show: boolean) => void;

  showDetails: boolean;
  setShowDetails: (show: boolean) => void;

  showDates: boolean;
  setShowDates: (show: boolean) => void;

  // Zoom and pan
  zoom: number;
  setZoom: (zoom: number) => void;

  pan: { x: number; y: number };
  setPan: (pan: { x: number; y: number }) => void;

  // Reset state
  reset: () => void;
}

export const useVisualizationStore = create<VisualizationState>((set) => ({
  currentFormat: "hierarchical",
  setCurrentFormat: (format) => set({ currentFormat: format }),

  data: null,
  setData: (data) => set({ data }),

  isLoading: false,
  setIsLoading: (loading) => set({ isLoading: loading }),

  error: null,
  setError: (error) => set({ error }),

  showPhotos: true,
  setShowPhotos: (show) => set({ showPhotos: show }),

  showDetails: false,
  setShowDetails: (show) => set({ showDetails: show }),

  showDates: true,
  setShowDates: (show) => set({ showDates: show }),

  zoom: 1,
  setZoom: (zoom) => set({ zoom }),

  pan: { x: 0, y: 0 },
  setPan: (pan) => set({ pan }),

  reset: () =>
    set({
      currentFormat: "hierarchical",
      data: null,
      isLoading: false,
      error: null,
      showPhotos: true,
      showDetails: false,
      showDates: true,
      zoom: 1,
      pan: { x: 0, y: 0 },
    }),
}));

// Query keys
export const visualizationKeys = {
  hierarchical: (familyTreeId: string) => ["visualization", "hierarchical", familyTreeId] as const,
  radial: (familyTreeId: string) => ["visualization", "radial", familyTreeId] as const,
  vertical: (familyTreeId: string) => ["visualization", "vertical", familyTreeId] as const,
  horizontal: (familyTreeId: string) => ["visualization", "horizontal", familyTreeId] as const,
  statistics: (familyTreeId: string) => ["visualization", "statistics", familyTreeId] as const,
};

// TanStack Query hooks
export function useHierarchicalVisualization(
  familyTreeId: string,
  rootMemberId?: string,
  maxDepth = 5
) {
  return useQuery<VisualizationData>({
    queryKey: [...visualizationKeys.hierarchical(familyTreeId), rootMemberId, maxDepth],
    queryFn: async () => {
      const response = await fetch(
        `/api/v1/family-trees/${familyTreeId}/visualization/hierarchical?root_member_id=${rootMemberId || ""}&max_depth=${maxDepth}`
      );
      if (!response.ok) {
        throw new Error("Failed to fetch hierarchical visualization");
      }
      return response.json();
    },
    enabled: !!familyTreeId,
  });
}

export function useRadialVisualization(
  familyTreeId: string,
  rootMemberId?: string,
  maxDepth = 5
) {
  return useQuery<VisualizationData>({
    queryKey: [...visualizationKeys.radial(familyTreeId), rootMemberId, maxDepth],
    queryFn: async () => {
      const response = await fetch(
        `/api/v1/family-trees/${familyTreeId}/visualization/radial?root_member_id=${rootMemberId || ""}&max_depth=${maxDepth}`
      );
      if (!response.ok) {
        throw new Error("Failed to fetch radial visualization");
      }
      return response.json();
    },
    enabled: !!familyTreeId,
  });
}

export function useVerticalVisualization(
  familyTreeId: string,
  rootMemberId?: string,
  maxDepth = 5
) {
  return useQuery<VisualizationData>({
    queryKey: [...visualizationKeys.vertical(familyTreeId), rootMemberId, maxDepth],
    queryFn: async () => {
      const response = await fetch(
        `/api/v1/family-trees/${familyTreeId}/visualization/vertical?root_member_id=${rootMemberId || ""}&max_depth=${maxDepth}`
      );
      if (!response.ok) {
        throw new Error("Failed to fetch vertical visualization");
      }
      return response.json();
    },
    enabled: !!familyTreeId,
  });
}

export function useHorizontalVisualization(
  familyTreeId: string,
  rootMemberId?: string,
  maxDepth = 5
) {
  return useQuery<VisualizationData>({
    queryKey: [...visualizationKeys.horizontal(familyTreeId), rootMemberId, maxDepth],
    queryFn: async () => {
      const response = await fetch(
        `/api/v1/family-trees/${familyTreeId}/visualization/horizontal?root_member_id=${rootMemberId || ""}&max_depth=${maxDepth}`
      );
      if (!response.ok) {
        throw new Error("Failed to fetch horizontal visualization");
      }
      return response.json();
    },
    enabled: !!familyTreeId,
  });
}

export function useVisualizationStatistics(familyTreeId: string) {
  return useQuery<VisualizationStatistics>({
    queryKey: visualizationKeys.statistics(familyTreeId),
    queryFn: async () => {
      const response = await fetch(`/api/v1/family-trees/${familyTreeId}/visualization/statistics`);
      if (!response.ok) {
        throw new Error("Failed to fetch visualization statistics");
      }
      return response.json();
    },
    enabled: !!familyTreeId,
  });
}
