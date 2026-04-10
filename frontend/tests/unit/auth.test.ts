/**
 * Unit tests for authentication functions
 */

import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { login, logout, register, changePassword } from '../../src/services/auth';

// Mock API client
vi.mock('../../src/services/api', () => ({
  apiClient: {
    post: vi.fn(),
  },
}));

describe('Authentication Service', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  describe('login', () => {
    it('should successfully login with valid credentials', async () => {
      const mockResponse = {
        data: {
          access_token: 'test-token',
          refresh_token: 'test-refresh-token',
          user: {
            id: 'test-user-id',
            email: 'test@example.com',
            username: 'testuser',
          },
        },
      };

      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.post).mockResolvedValue(mockResponse);

      const result = await login('test@example.com', 'password123');

      expect(apiClient.post).toHaveBeenCalledWith('/api/v1/auth/login', {
        email: 'test@example.com',
        password: 'password123',
      });
      expect(result).toEqual(mockResponse.data);
    });

    it('should handle login failure with invalid credentials', async () => {
      const mockError = {
        response: {
          status: 401,
          data: {
            error: {
              message: 'Invalid email or password',
            },
          },
        },
      };

      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.post).mockRejectedValue(mockError);

      await expect(
        login('test@example.com', 'wrong-password')
      ).rejects.toThrow('Invalid email or password');
    });

    it('should store tokens in localStorage after successful login', async () => {
      const mockResponse = {
        data: {
          access_token: 'test-token',
          refresh_token: 'test-refresh-token',
        },
      };

      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.post).mockResolvedValue(mockResponse);

      const localStorageMock = vi.spyOn(localStorage, 'setItem');

      await login('test@example.com', 'password123');

      expect(localStorageMock).toHaveBeenCalledWith(
        'access_token',
        'test-token'
      );
      expect(localStorageMock).toHaveBeenCalledWith(
        'refresh_token',
        'test-refresh-token'
      );
    });
  });

  describe('register', () => {
    it('should successfully register new user', async () => {
      const userData = {
        email: 'newuser@example.com',
        username: 'newuser',
        password: 'Password123!',
        first_name: 'New',
        last_name: 'User',
      };

      const mockResponse = {
        data: {
          id: 'new-user-id',
          email: userData.email,
          username: userData.username,
        },
      };

      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.post).mockResolvedValue(mockResponse);

      const result = await register(userData);

      expect(apiClient.post).toHaveBeenCalledWith(
        '/api/v1/auth/register',
        userData
      );
      expect(result).toEqual(mockResponse.data);
    });

    it('should handle registration with duplicate email', async () => {
      const userData = {
        email: 'existing@example.com',
        username: 'newuser',
        password: 'Password123!',
        first_name: 'New',
        last_name: 'User',
      };

      const mockError = {
        response: {
          status: 400,
          data: {
            error: {
              message: 'Email already exists',
            },
          },
        },
      };

      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.post).mockRejectedValue(mockError);

      await expect(register(userData)).rejects.toThrow('Email already exists');
    });

    it('should validate password strength', async () => {
      const userData = {
        email: 'newuser@example.com',
        username: 'newuser',
        password: 'weak', // Too weak
        first_name: 'New',
        last_name: 'User',
      };

      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.post).mockRejectedValue({
        response: {
          status: 422,
          data: {
            error: {
              message: 'Password does not meet requirements',
            },
          },
        },
      });

      await expect(register(userData)).rejects.toThrow();
    });
  });

  describe('logout', () => {
    it('should clear tokens from localStorage', () => {
      const localStorageMock = vi.spyOn(localStorage, 'removeItem');

      logout();

      expect(localStorageMock).toHaveBeenCalledWith('access_token');
      expect(localStorageMock).toHaveBeenCalledWith('refresh_token');
    });

    it('should call logout endpoint if token exists', async () => {
      vi.spyOn(localStorage, 'getItem').mockReturnValue('test-token');

      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.post).mockResolvedValue({ data: { success: true } });

      await logout();

      expect(apiClient.post).toHaveBeenCalledWith('/api/v1/auth/logout');
    });
  });

  describe('changePassword', () => {
    it('should successfully change password', async () => {
      const passwordData = {
        old_password: 'oldPassword123',
        new_password: 'newPassword123!',
        confirm_password: 'newPassword123!',
      };

      const mockResponse = {
        data: {
          message: 'Password changed successfully',
        },
      };

      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.post).mockResolvedValue(mockResponse);

      const result = await changePassword(passwordData);

      expect(apiClient.post).toHaveBeenCalledWith(
        '/api/v1/auth/change-password',
        passwordData
      );
      expect(result).toEqual(mockResponse.data);
    });

    it('should reject if new passwords do not match', async () => {
      const passwordData = {
        old_password: 'oldPassword123',
        new_password: 'newPassword123!',
        confirm_password: 'differentPassword123!',
      };

      const mockError = {
        response: {
          status: 400,
          data: {
            error: {
              message: 'New passwords do not match',
            },
          },
        },
      };

      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.post).mockRejectedValue(mockError);

      await expect(changePassword(passwordData)).rejects.toThrow(
        'New passwords do not match'
      );
    });

    it('should reject if old password is incorrect', async () => {
      const passwordData = {
        old_password: 'wrongPassword',
        new_password: 'newPassword123!',
        confirm_password: 'newPassword123!',
      };

      const mockError = {
        response: {
          status: 401,
          data: {
            error: {
              message: 'Old password is incorrect',
            },
          },
        },
      };

      const { apiClient } = await import('../../src/services/api');
      vi.mocked(apiClient.post).mockRejectedValue(mockError);

      await expect(changePassword(passwordData)).rejects.toThrow(
        'Old password is incorrect'
      );
    });
  });
});
