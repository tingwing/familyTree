import apiClient from "./api";

interface ExportRequest {
  format: string;
  quality: string;
  includeWatermark: boolean;
}

export async function exportFamilyTree(
  familyTreeId: string,
  options: ExportRequest,
): Promise<Blob> {
  const response = await apiClient.post(
    `/api/v1/exports/family-tree/${familyTreeId}/export`,
    options,
    { responseType: "blob" },
  );
  return response.data;
}

export async function exportMembers(memberId: string): Promise<Blob> {
  const response = await apiClient.post(
    `/api/v1/exports/members/${memberId}`,
    {},
    { responseType: "blob" },
  );
  return response.data;
}

export async function getExportStatus(exportId: string) {
  const response = await apiClient.get<{
    id: string;
    status: string;
    progress: number;
    created_at: string;
  }>(`/api/v1/exports/family-tree/${exportId}/status`);
  return response.data;
}

export function downloadFile(blob: Blob, filename: string) {
  const url = window.URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  window.URL.revokeObjectURL(url);
}
