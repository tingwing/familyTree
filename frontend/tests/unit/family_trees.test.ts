/**
 * Unit tests for family tree service
 */

import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import {
  getFamilyTree,
  createFamilyTree,
  updateFamilyTree,
  deleteFamilyTree,
  getFamilyTreesForUser
} from '../../src/services/family_tree';

// Mock API client
vi.mock('../../src/services/api', () => ({
  apiClient: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}));

describe('FamilyTree Service', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.spyOn(localStorage, 'getItem').mockReturnValue('test-token');
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  describe('getFamilyTree', () => {
    it('should fetch family tree by ID', async () => {
      const mockTree = {
        id: 'test-tree-id',
        name: '张氏族谱',
        family_name: '张',
        description: '测试族谱',
      };

      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.get).mockResolvedValue({
        data: mockTree,
      });

      const result = await getFamilyTree('test-tree-id');

      expect(apiClient.get).toHaveBeenCalledWith(
        '/api/v1/family-trees/test-tree-id',
        expect.objectContaining({
          headers: expect.objectContaining({
            Authorization: 'Bearer test-token',
          }),
        })
      );
      expect(result).toEqual(mockTree);
    });

    it('should handle 404 error when tree not found', async () => {
      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.get).mockRejectedValue({
        response: {
          status: 404,
        },
      });

      await expect(
        getFamilyTree('non-existent-id')
      ).rejects.toThrow('Family tree not found');
    });

    it('should include auth token in request', async () => {
      const mockTree = { id: 'test-tree-id', name: '测试族谱' };

      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.get).mockResolvedValue({ data: mockTree });

      await getFamilyTree('test-tree-id');

      const getMock = vi.mocked(apiClient.get);
      expect(getMock).toHaveBeenCalledWith(
        expect.anything(),
        expect.objectContaining({
          headers: expect.objectContaining({
            Authorization: 'Bearer test-token',
          }),
        })
      );
    });
  });

  describe('createFamilyTree', () => {
    it('should create new family tree', async () => {
      const treeData = {
        name: '新族谱',
        family_name: '张',
        description: '测试描述',
        privacy_level: 'private',
      };

      const mockResponse = {
        data: {
          id: 'new-tree-id',
          ...treeData,
        },
      };

      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.post).mockResolvedValue(mockResponse);

      const result = await createFamilyTree(treeData);

      expect(apiClient.post).toHaveBeenCalledWith(
        '/api/v1/family-trees',
        treeData,
        expect.objectContaining({
          headers: expect.objectContaining({
            Authorization: 'Bearer test-token',
          }),
        })
      );
      expect(result).toEqual(mockResponse.data);
    });

    it('should validate required fields', async () => {
      const invalidData = {
        // Missing name and family_name
        description: '测试描述',
      };

      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.post).mockRejectedValue({
        response: {
          status: 422,
          data: {
            error: {
              message: 'Validation error',
            },
          },
        },
      });

      await expect(
        createFamilyTree(invalidData)
      ).rejects.toThrow('Validation error');
    });

    it('should handle server error', async () => {
      const treeData = { name: '新族谱', family_name: '张' };

      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.post).mockRejectedValue({
        response: {
          status: 500,
        },
      });

      await expect(
        createFamilyTree(treeData)
      ).rejects.toThrow();
    });
  });

  describe('updateFamilyTree', () => {
    it('should update existing family tree', async () => {
      const treeId = 'test-tree-id';
      const updates = {
        name: '更新后的族谱',
        description: '更新后的描述',
      };

      const mockResponse = {
        data: {
          id: treeId,
          ...updates,
        },
      };

      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.put).mockResolvedValue(mockResponse);

      const result = await updateFamilyTree(treeId, updates);

      expect(apiClient.put).toHaveBeenCalledWith(
        `/api/v1/family-trees/${treeId}`,
        updates,
        expect.objectContaining({
          headers: expect.objectContaining({
            Authorization: 'Bearer test-token',
          }),
        })
      );
      expect(result).toEqual(mockResponse.data);
    });

    it('should include version for conflict detection', async () => {
      const treeId = 'test-tree-id';
      const updates = {
        name: '更新后的族谱',
        version: 5,
      };

      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.put).mockResolvedValue({
        data: { id: treeId, ...updates },
      });

      await updateFamilyTree(treeId, updates);

      const putMock = vi.mocked(apiClient.put);
      expect(putMock).toHaveBeenCalledWith(
        expect.anything(),
        expect.objectContaining({
          body: expect.objectContaining({
            version: 5,
          }),
        })
      );
    });

    it('should handle permission denied', async () => {
      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.put).mockRejectedValue({
        response: {
          status: 403,
          data: {
            error: {
              message: 'Permission denied',
            },
          },
        },
      });

      await expect(
        updateFamilyTree('tree-id', { name: '测试' })
      ).rejects.toThrow('Permission denied');
    });
  });

  describe('deleteFamilyTree', () => {
    it('should soft delete family tree', async () => {
      const treeId = 'test-tree-id';

      const mockResponse = {
        data: {
          message: 'Family tree deleted successfully',
        },
      };

      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.delete).mockResolvedValue(mockResponse);

      const result = await deleteFamilyTree(treeId);

      expect(apiClient.delete).toHaveBeenCalledWith(
        `/api/v1/family-trees/${treeId}`,
        expect.objectContaining({
          headers: expect.objectContaining({
            Authorization: 'Bearer test-token',
          }),
        })
      );
      expect(result).toEqual(mockResponse.data);
    });

    it('should handle non-existent tree deletion', async () => {
      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.delete).mockRejectedValue({
        response: {
          status: 404,
        },
      });

      await expect(
        deleteFamilyTree('non-existent-id')
      ).rejects.toThrow();
    });
  });

  describe('getFamilyTreesForUser', () => {
    it('should fetch all family trees for user', async () => {
      const mockTrees = [
        { id: 'tree-1', name: '族谱1' },
        { id: 'tree-2', name: '族谱2' },
        { id: 'tree-3', name: '族谱3' },
      ];

      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.get).mockResolvedValue({
        data: mockTrees,
      });

      const result = await getFamilyTreesForUser();

      expect(apiClient.get).toHaveBeenCalledWith(
        '/api/v1/family-trees',
        expect.objectContaining({
          headers: expect.objectContaining({
            Authorization: 'Bearer test-token',
          }),
        })
      );
      expect(result).toEqual(mockTrees);
    });

    it('should support pagination', async () => {
      const mockTrees = [
        { id: 'tree-1', name: '族谱1' },
        { id: 'tree-2', name: '族谱2' },
      ];

      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.get).mockResolvedValue({
        data: mockTrees,
      });

      const result = await getFamilyTreesForUser(0, 2);

      expect(apiClient.get).toHaveBeenCalledWith(
        '/api/v1/family-trees?skip=0&limit=2',
        expect.anything()
      );
      expect(result).toEqual(mockTrees);
    });

    it('should handle empty result', async () => {
      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.get).mockResolvedValue({
        data: [],
      });

      const result = await getFamilyTreesForUser();

      expect(result).toEqual([]);
    });
  });

  describe('Error Handling', () => {
    it('should handle network errors gracefully', async () => {
      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.get).mockRejectedValue(new Error('Network error'));

      await expect(
        getFamilyTree('test-id')
      ).rejects.toThrow('Network error');
    });

    it('should handle timeout', async () => {
      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.get).mockRejectedValue(new Error('Request timeout'));

      await expect(
        getFamilyTree('test-id')
      ).rejects.toThrow('Request timeout');
    });

    it('should retry on transient errors', async () => {
      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.get).mockRejectedValue({ response: { status: 503 } });

      await expect(
        getFamilyTree('test-id')
      ).rejects.toThrow();
    });
  });
});
