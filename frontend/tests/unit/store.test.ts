/**
 * Unit tests for UI state store
 */

import { describe, it, expect, beforeEach, afterEach } from 'vitest';
import {
  useUIStore,
  UIStore,
  INITIAL_STATE,
} from '../../src/store/ui';

describe('UI Store', () => {
  let store: UIStore;

  beforeEach(() => {
    // Reset to initial state before each test
    store = useUIStore.getState();
  });

  afterEach(() => {
    // Clean up
    vi.clearAllMocks();
  });

  describe('Initial State', () => {
    it('should have correct initial state', () => {
      expect(store).toEqual(INITIAL_STATE);
    });

    it('should start with empty selected member', () => {
      expect(store.selectedMemberId).toBeNull();
    });

    it('should start with side panel closed', () => {
      expect(store.isSidePanelOpen).toBe(false);
    });

    it('should start with empty notification', () => {
      expect(store.notification).toBeNull();
    });

    it('should start with loading false', () => {
      expect(store.isLoading).toBe(false);
    });
  });

  describe('Actions', () => {
    describe('setSelectedMemberId', () => {
      it('should update selected member ID', () => {
        const newMemberId = 'member-123';

        useUIStore.getState().setSelectedMemberId(newMemberId);

        expect(useUIStore.getState().selectedMemberId).toBe(newMemberId);
      });

      it('should clear selected member ID when passed null', () => {
        useUIStore.getState().setSelectedMemberId('member-123');
        useUIStore.getState().setSelectedMemberId(null);

        expect(useUIStore.getState().selectedMemberId).toBeNull();
      });

      it('should update hasSelectedMember flag', () => {
        const memberId = 'member-123';

        useUIStore.getState().setSelectedMemberId(memberId);

        expect(useUIStore.getState().hasSelectedMember).toBe(true);
      });
    });

    describe('setSidePanelOpen', () => {
      it('should open side panel', () => {
        useUIStore.getState().setSidePanelOpen(true);

        expect(useUIStore.getState().isSidePanelOpen).toBe(true);
      });

      it('should close side panel', () => {
        useUIStore.getState().setSidePanelOpen(false);

        expect(useUIStore.getState().isSidePanelOpen).toBe(false);
      });
    });

    describe('setNotification', () => {
      it('should set success notification', () => {
        const notification = {
          type: 'success',
          message: '操作成功',
        };

        useUIStore.getState().setNotification(notification);

        expect(useUIStore.getState().notification).toEqual(notification);
        expect(useUIStore.getState().notification?.type).toBe('success');
      });

      it('should set error notification', () => {
        const notification = {
          type: 'error',
          message: '操作失败',
        };

        useUIStore.getState().setNotification(notification);

        expect(useUIStore.getState().notification).toEqual(notification);
        expect(useUIStore.getState().notification?.type).toBe('error');
      });

      it('should set warning notification', () => {
        const notification = {
          type: 'warning',
          message: '请确认操作',
        };

        useUIStore.getState().setNotification(notification);

        expect(useUIStore.getState().notification).toEqual(notification);
        expect(useUIStore.getState().notification?.type).toBe('warning');
      });

      it('should clear notification when passed null', () => {
        useUIStore.getState().setNotification({
          type: 'success',
          message: '测试消息',
        });
        useUIStore.getState().setNotification(null);

        expect(useUIStore.getState().notification).toBeNull();
      });

      it('should auto-clear notification after timeout', (done) => {
        const notification = {
          type: 'success',
          message: '测试消息',
        };

        const setTimeoutMock = vi.spyOn(global, 'setTimeout');
        useUIStore.getState().setNotification(notification);

        // Fast forward timers
        vi.advanceTimersByTime(5000);

        // Check if clearNotification was called
        setTimeoutMock.mock.calls.forEach((call) => {
          if (call[0] === useUIStore.getState().clearNotification) {
            done();
          }
        });
      }, 5000);
    });

    describe('setLoading', () => {
      it('should set loading to true', () => {
        useUIStore.getState().setLoading(true);

        expect(useUIStore.getState().isLoading).toBe(true);
      });

      it('should set loading to false', () => {
        useUIStore.getState().setLoading(true);
        useUIStore.getState().setLoading(false);

        expect(useUIStore.getState().isLoading).toBe(false);
      });
    });

    describe('resetUIState', () => {
      it('should reset to initial state', () => {
        // First modify some state
        useUIStore.getState().setSelectedMemberId('member-123');
        useUIStore.getState().setSidePanelOpen(true);
        useUIStore.getState().setLoading(true);
        useUIStore.getState().setNotification({
          type: 'error',
          message: '测试错误',
        });

        // Then reset
        useUIStore.getState().resetUIState();

        expect(useUIStore.getState()).toEqual(INITIAL_STATE);
      });

      it('should clear all state properties', () => {
        useUIStore.getState().setSelectedMemberId('member-123');
        useUIStore.getState().setSidePanelOpen(true);
        useUIStore.getState().setNotification({
          type: 'success',
          message: '测试成功',
        });

        useUIStore.getState().resetUIState();

        expect(useUIStore.getState().selectedMemberId).toBeNull();
        expect(useUIStore.getState().isSidePanelOpen).toBe(false);
        expect(useUIStore.getState().notification).toBeNull();
      });
    });
  });

  describe('Computed Properties', () => {
    describe('hasSelectedMember', () => {
      it('should be true when member is selected', () => {
        useUIStore.getState().setSelectedMemberId('member-123');

        expect(useUIStore.getState().hasSelectedMember).toBe(true);
      });

      it('should be false when no member is selected', () => {
        useUIStore.getState().setSelectedMemberId(null);

        expect(useUIStore.getState().hasSelectedMember).toBe(false);
      });
    });

    describe('notificationType', () => {
      it('should return notification type when notification exists', () => {
        const notification = {
          type: 'success',
          message: '测试消息',
        };

        useUIStore.getState().setNotification(notification);

        expect(useUIStore.getState().notificationType).toBe('success');
      });

      it('should return null when no notification', () => {
        useUIStore.getState().setNotification(null);

        expect(useUIStore.getState().notificationType).toBeNull();
      });
    });
  });

  describe('Persistence', () => {
    it('should persist state to localStorage', () => {
      const localStorageMock = vi.spyOn(localStorage, 'setItem');

      useUIStore.getState().setSelectedMemberId('member-123');

      expect(localStorageMock).toHaveBeenCalled();
      expect(localStorageMock).toHaveBeenCalledWith(
        'ui_state',
        expect.any(String)
      );
    });

    it('should load state from localStorage on init', () => {
      const mockState = {
        selectedMemberId: 'member-456',
        isSidePanelOpen: true,
        notification: null,
        isLoading: false,
      };

      vi.spyOn(localStorage, 'getItem').mockReturnValue(
        JSON.stringify(mockState)
      );

      // Re-import store to trigger init
      const { useUIStore: useUIStoreReload } = require('../../src/store/ui');

      const initialState = useUIStoreReload.getState();

      expect(initialState.selectedMemberId).toBe('member-456');
      expect(initialState.isSidePanelOpen).toBe(true);
    });

    it('should handle corrupted localStorage gracefully', () => {
      vi.spyOn(localStorage, 'getItem').mockReturnValue('invalid-json');

      const { useUIStore: useUIStoreReload } = require('../../src/store/ui');

      // Should not throw and fall back to initial state
      const initialState = useUIStoreReload.getState();

      expect(initialState).toEqual(INITIAL_STATE);
    });
  });

  describe('Integration with Components', () => {
    it('should support concurrent updates', () => {
      const store1 = useUIStore.getState();
      const store2 = useUIStore.getState();

      store1.setLoading(true);
      store2.setSidePanelOpen(true);

      expect(store1.isLoading).toBe(true);
      expect(store2.isSidePanelOpen).toBe(true);
    });

    it('should notify components on state change', () => {
      const listenerMock = vi.fn();

      useUIStore.subscribe(
        (state) => listenerMock(state)
      );

      useUIStore.getState().setNotification({
        type: 'success',
        message: '测试',
      });

      expect(listenerMock).toHaveBeenCalledWith(
        expect.objectContaining({
          notification: expect.objectContaining({
            type: 'success',
          }),
        })
      );
    });
  });

  describe('Edge Cases', () => {
    it('should handle rapid state updates', () => {
      for (let i = 0; i < 100; i++) {
        useUIStore.getState().setLoading(i % 2 === 0);
        useUIStore.getState().setSidePanelOpen(i % 3 === 0);
      }

      const finalState = useUIStore.getState();

      expect(finalState.isLoading).toBe(true); // Last update
      expect(finalState.isSidePanelOpen).toBe(false); // Last update
    });

    it('should handle multiple notifications in sequence', () => {
      const notifications = [
        { type: 'success', message: '消息1' },
        { type: 'error', message: '错误消息' },
        { type: 'warning', message: '警告消息' },
      ];

      notifications.forEach((notif) => {
        useUIStore.getState().setNotification(notif);
      });

      const finalNotification = useUIStore.getState().notification;

      expect(finalNotification).toEqual(notifications[2]);
    });

    it('should handle undefined member ID', () => {
      useUIStore.getState().setSelectedMemberId(undefined as any);

      expect(useUIStore.getState().selectedMemberId).toBeNull();
    });

    it('should handle invalid notification type', () => {
      const invalidNotification = {
        type: 'invalid_type',
        message: '测试',
      };

      useUIStore.getState().setNotification(
        invalidNotification as any
      );

      expect(useUIStore.getState().notification).toEqual(
        invalidNotification
      );
    });
  });
});
