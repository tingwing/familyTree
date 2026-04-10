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
  const response = await apiClient.post<Blob>(
    `/api/v1/exports/family-tree/${familyTreeId}/export`,
    options,
    {
      responseType: "blob",
    headers: {
        "Content-Type": "application/json",
      },
    }
  );

  if (!response.ok) {
    const errorData = await response.json();
    throw new Error(errorData.detail || "导出失败");
  }

  return await response.blob();
}

export async function exportMembers(memberId: string): Promise<Blob> {
  const response = await apiClient.post<Blob>(
    `/api/v1/exports/members/${memberId}`,
    {
      responseType: "blob",
      headers: {
        "Content-Type": "application/json",
      },
    }
  );

  if (!response.ok) {
    const errorData = await response.json();
    throw new Error(errorData.detail || "导出失败");
  }

  return await response.blob();
}

export async function getExportStatus(exportId: string) {
  const response = await apiClient.get<{
    id: string;
    status: string;
    progress: number;
    created_at: string;
  }>(`/api/v1/exports/family-tree/{exportId}/status/${exportId}`);

  return response.data;
}

export function downloadFile(blob: Blob, filename: string) {
  const url = window.URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  document.body.removeChild(link);
  window.URL.revokeObjectURL(url);
}
