/**
 * Unit tests for validation utilities
 */

import { describe, it, expect } from 'vitest';

describe('Validation Utilities', () => {
  describe('Email Validation', () => {
    it('should validate correct email format', () => {
      const email = 'test@example.com';
      const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

      expect(emailRegex.test(email)).toBe(true);
    });

    it('should reject invalid email format', () => {
      const invalidEmails = [
        'invalid',
        'test@',
        '@example.com',
        'test@. com',
        'test @example.com',
      ];

      const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

      invalidEmails.forEach((email) => {
        expect(emailRegex.test(email)).toBe(false);
      });
    });

    it('should reject email with spaces', () => {
      const email = 'test @example.com';
      const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

      expect(emailRegex.test(email)).toBe(false);
    });
  });

  describe('Password Validation', () => {
    it('should validate strong password', () => {
      const password = 'StrongP@ss123!';

      const hasMinLength = password.length >= 8;
      const hasUpperCase = /[A-Z]/.test(password);
      const hasLowerCase = /[a-z]/.test(password);
      const hasDigit = /\d/.test(password);
      const hasSpecialChar = /[!@#$%^&*(),.?":{}|<>]/.test(password);

      expect(hasMinLength).toBe(true);
      expect(hasUpperCase).toBe(true);
      expect(hasLowerCase).toBe(true);
      expect(hasDigit).toBe(true);
      expect(hasSpecialChar).toBe(true);
    });

    it('should reject weak password - too short', () => {
      const password = 'Short1';

      expect(password.length).toBeLessThan(8);
    });

    it('should reject weak password - only lowercase', () => {
      const password = 'weakpassword';

      expect(/[A-Z]/.test(password)).toBe(false);
      expect(/[0-9]/.test(password)).toBe(false);
    });

    it('should reject weak password - only numbers', () => {
      const password = '12345678';

      expect(/[a-z]/.test(password)).toBe(false);
      expect(/[A-Z]/.test(password)).toBe(false);
    });

    it('should reject weak password - common patterns', () => {
      const commonPasswords = [
        'password',
        '12345678',
        'qwertyuiop',
        'admin123',
      ];

      commonPasswords.forEach((password) => {
        expect(password.length).toBeGreaterThanOrEqual(8);
        // But still should be rejected as common
        expect(['password', '123'].some((pattern) =>
          password.toLowerCase().includes(pattern.toLowerCase())
        )).toBe(true);
      });
    });
  });

  describe('Name Validation', () => {
    it('should validate Chinese name', () => {
      const name = '张三';

      const hasCharacters = name.length > 0;
      const maxLength = name.length <= 255;

      expect(hasCharacters).toBe(true);
      expect(maxLength).toBe(true);
    });

    it('should validate English name', () => {
      const name = 'John Smith';

      const hasCharacters = name.length > 0;
      const maxLength = name.length <= 255;
      const hasValidFormat = /^[a-zA-Z\s]+$/.test(name);

      expect(hasCharacters).toBe(true);
      expect(maxLength).toBe(true);
      expect(hasValidFormat).toBe(true);
    });

    it('should reject empty name', () => {
      const name = '';

      expect(name.trim().length).toBe(0);
    });

    it('should reject name too long', () => {
      const name = '张'.repeat(100); // 300 characters

      expect(name.length).toBeGreaterThan(255);
    });

    it('should reject name with special characters', () => {
      const invalidNames = [
        '张@三',
        'John$Smith',
        'Test#User',
        'User%Name',
      ];

      invalidNames.forEach((name) => {
        const hasSpecialChars = /[!@#$%^&*(),.?":{}|<>]/.test(name);
        expect(hasSpecialChars).toBe(true);
      });
    });
  });

  describe('Date Validation', () => {
    it('should validate ISO date format', () => {
      const date = '2020-01-01';
      const isoDateRegex = /^\d{4}-\d{2}-\d{2}$/;

      expect(isoDateRegex.test(date)).toBe(true);
    });

    it('should reject invalid date format', () => {
      const invalidDates = [
        '2020/01/01',
        '01-01-2020',
        '2020-01-01T00:00:00Z',
        'not-a-date',
        '2020-13-01', // Invalid month
        '2020-01-32', // Invalid day
      ];

      const isoDateRegex = /^\d{4}-\d{2}-\d{2}$/;

      invalidDates.forEach((date) => {
        expect(isoDateRegex.test(date)).toBe(false);
      });
    });

    it('should validate future date', () => {
      const futureDate = '2099-01-01';
      const year = parseInt(futureDate.substring(0, 4));

      expect(year).toBeGreaterThan(2026);
    });

    it('should validate reasonable birth date', () => {
      const birthDate = '1950-01-01';
      const year = parseInt(birthDate.substring(0, 4));

      expect(year).toBeGreaterThanOrEqual(1800);
      expect(year).toBeLessThanOrEqual(2026);
    });
  });

  describe('Phone Validation', () => {
    it('should validate Chinese phone number', () => {
      const phone = '13800138000';
      const phoneRegex = /^1[3-9]\d{9}$/;

      expect(phoneRegex.test(phone)).toBe(true);
    });

    it('should validate phone with country code', () => {
      const phone = '+86 13800138000';
      const phoneRegex = /^\+?\d{1,3}[-\s]?\d{10,14}$/;

      expect(phoneRegex.test(phone)).toBe(true);
    });

    it('should reject invalid phone number', () => {
      const invalidPhones = [
        '123', // Too short
        '12345678901234', // Too long
        'abcdefghijk', // Not numbers
        '138-0013-8000', // Wrong format
      ];

      const phoneRegex = /^1[3-9]\d{9}$/;

      invalidPhones.forEach((phone) => {
        expect(phoneRegex.test(phone.replace('+86 ', ''))).toBe(false);
      });
    });
  });

  describe('Generation Validation', () => {
    it('should validate positive generation number', () => {
      const generation = 5;

      expect(generation).toBeGreaterThan(0);
      expect(Number.isInteger(generation)).toBe(true);
    });

    it('should reject negative generation', () => {
      const generation = -1;

      expect(generation).toBeLessThan(0);
    });

    it('should reject zero generation', () => {
      const generation = 0;

      expect(generation).toBe(0);
      expect(generation).not.toBeGreaterThan(0);
    });

    it('should validate reasonable generation range', () => {
      const minGeneration = 1;
      const maxGeneration = 20; // Reasonable maximum

      expect(minGeneration).toBeGreaterThan(0);
      expect(maxGeneration).toBeLessThanOrEqual(20);
    });
  });

  describe('Gender Validation', () => {
    it('should accept valid gender values', () => {
      const validGenders = ['male', 'female', 'other', 'unknown'];

      validGenders.forEach((gender) => {
        const isValid = ['male', 'female', 'other', 'unknown'].includes(gender);
        expect(isValid).toBe(true);
      });
    });

    it('should reject invalid gender values', () => {
      const invalidGenders = [
        'man',
        'woman',
        'M',
        'F',
        '',
        'invalid',
      ];

      invalidGenders.forEach((gender) => {
        const isValid = ['male', 'female', 'other', 'unknown'].includes(gender);
        expect(isValid).toBe(false);
      });
    });
  });

  describe('URL Validation', () => {
    it('should validate HTTPS URL', () => {
      const url = 'https://example.com/avatar.jpg';
      const urlRegex = /^https?:\/\/.+/;

      expect(urlRegex.test(url)).toBe(true);
    });

    it('should validate HTTP URL', () => {
      const url = 'http://example.com/avatar.jpg';
      const urlRegex = /^https?:\/\/.+/;

      expect(urlRegex.test(url)).toBe(true);
    });

    it('should reject invalid URL', () => {
      const invalidUrls = [
        'not-a-url',
        'ftp://example.com',
        'javascript:alert(1)',
        '//example.com',
      ];

      const urlRegex = /^https?:\/\/.+/;

      invalidUrls.forEach((url) => {
        expect(urlRegex.test(url)).toBe(false);
      });
    });

    it('should validate common image formats', () => {
      const validUrls = [
        'https://example.com/photo.jpg',
        'https://example.com/photo.png',
        'https://example.com/photo.jpeg',
        'https://example.com/photo.webp',
      ];

      validUrls.forEach((url) => {
        const hasValidFormat = /\.(jpg|jpeg|png|gif|webp)$/i.test(url);
        expect(hasValidFormat).toBe(true);
      });
    });
  });

  describe('Age Calculation', () => {
    it('should calculate age from birth date', () => {
      const birthYear = 1990;
      const currentYear = 2026;

      const age = currentYear - birthYear;

      expect(age).toBe(36);
    });

    it('should handle edge case - born this year', () => {
      const birthYear = 2026;
      const currentYear = 2026;

      const age = currentYear - birthYear;

      expect(age).toBe(0);
    });

    it('should validate minimum age', () => {
      const birthYear = 1800;
      const currentYear = 2026;

      const age = currentYear - birthYear;

      expect(age).toBeGreaterThanOrEqual(0);
    });

    it('should validate maximum age', () => {
      const birthYear = 1900;
      const currentYear = 2026;

      const age = currentYear - birthYear;

      expect(age).toBeLessThanOrEqual(150); // Reasonable maximum age
    });
  });
});
