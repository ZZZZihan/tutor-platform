import { classApi, homeworkApi, submissionApi } from '../src/lib/api';

// Mock localStorage
const localStorageMock = {
  getItem: jest.fn(),
  setItem: jest.fn(),
  removeItem: jest.fn(),
  clear: jest.fn(),
};
Object.defineProperty(global, 'localStorage', { value: localStorageMock });

describe('API Client', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    (global.fetch as jest.Mock).mockReset();
    (global.fetch as jest.fn).mockImplementation(() => Promise.resolve({
      ok: true,
      json: () => Promise.resolve({}),
    }));
    localStorage.getItem.mockReset();
  });

  describe('classApi', () => {
    it('should add Authorization header when token exists', async () => {
      localStorage.getItem.mockReturnValue('test-token');
      (global.fetch as jest.Mock).mockResolvedValue({
        ok: true,
        json: () => Promise.resolve({ id: 1, name: 'Test Class' }),
      });

      await classApi.get(1);

      expect(global.fetch).toHaveBeenCalledWith(
        expect.stringContaining('/api/classes/1'),
        expect.objectContaining({
          headers: expect.objectContaining({
            Authorization: 'Bearer test-token',
          }),
        })
      );
    });

    it('should handle 204 No Content response', async () => {
      (global.fetch as jest.Mock).mockResolvedValue({
        ok: true,
        status: 204,
      });

      const result = await classApi.delete(1);
      expect(result).toBeUndefined();
    });

    it('should throw error on 401', async () => {
      (global.fetch as jest.Mock).mockResolvedValue({
        ok: false,
        status: 401,
        json: () => Promise.resolve({ detail: 'Unauthorized' }),
      });

      await expect(classApi.list()).rejects.toThrow('Unauthorized');
    });

    it('should throw generic error on non-JSON error response', async () => {
      // Mock fetch that rejects on json() call
      (global.fetch as jest.Mock).mockResolvedValue({
        ok: false,
        status: 500,
        json: () => Promise.reject(new Error('not json')),
      });

      await expect(classApi.list()).rejects.toThrow();
    });
  });

  describe('homeworkApi', () => {
    it('should create homework with correct payload', async () => {
      (global.fetch as jest.Mock).mockResolvedValue({
        ok: true,
        json: () => Promise.resolve({ id: 1, title: 'Test' }),
      });

      await homeworkApi.create(1, {
        title: 'Test',
        content: 'Content',
        deadline: '2026-12-31T23:59:59Z',
      });

      expect(global.fetch).toHaveBeenCalledWith(
        expect.stringContaining('/api/classes/1/homework'),
        expect.objectContaining({
          method: 'POST',
          body: JSON.stringify({
            title: 'Test',
            content: 'Content',
            deadline: '2026-12-31T23:59:59Z',
          }),
        })
      );
    });
  });

  describe('submissionApi', () => {
    it('should submit homework with content', async () => {
      (global.fetch as jest.Mock).mockResolvedValue({
        ok: true,
        json: () => Promise.resolve({ id: 1, status: 'pending' }),
      });

      await submissionApi.submit(1, { content: 'My answer' });

      expect(global.fetch).toHaveBeenCalledWith(
        expect.stringContaining('/api/homework/1/submit'),
        expect.objectContaining({
          method: 'POST',
          body: JSON.stringify({ content: 'My answer' }),
        })
      );
    });
  });
});
