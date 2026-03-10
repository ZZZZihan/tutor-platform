// API Client for Tutor Platform
import { Class, ClassMember, Homework, HomeworkSubmission, ReviewReminder } from '../types';

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8001';

async function fetcher<T>(url: string, options?: RequestInit): Promise<T> {
  const token = typeof window !== 'undefined' ? localStorage.getItem('token') : null;

  const res = await fetch(`${BASE_URL}${url}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options?.headers,
    },
  });

  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: 'An unknown error occurred' }));
    throw new Error(error.detail || 'API request failed');
  }

  if (res.status === 204) {
    return undefined as T;
  }

  return res.json();
}

// Class API
export const classApi = {
  create: (data: { name: string; description?: string }) =>
    fetcher<Class>('/api/classes', { method: 'POST', body: JSON.stringify(data) }),

  list: () =>
    fetcher<Class[]>('/api/classes'),

  get: (id: number) =>
    fetcher<Class>(`/api/classes/${id}`),

  update: (id: number, data: { name?: string; description?: string }) =>
    fetcher<Class>(`/api/classes/${id}`, { method: 'PUT', body: JSON.stringify(data) }),

  delete: (id: number) =>
    fetcher<void>(`/api/classes/${id}`, { method: 'DELETE' }),

  join: (inviteCode: string) =>
    fetcher<ClassMember>('/api/classes/join', { method: 'POST', body: JSON.stringify({ invite_code: inviteCode }) }),

  removeMember: (classId: number, userId: number) =>
    fetcher<void>(`/api/classes/${classId}/members/${userId}`, { method: 'DELETE' }),

  listMembers: (classId: number) =>
    fetcher<ClassMember[]>(`/api/classes/${classId}/members`),
};

// Homework API
export const homeworkApi = {
  create: (classId: number, data: { title: string; content: string; video_bvid?: string; deadline: string }) =>
    fetcher<Homework>(`/api/classes/${classId}/homework`, { method: 'POST', body: JSON.stringify(data) }),

  list: (classId: number) =>
    fetcher<Homework[]>(`/api/classes/${classId}/homework`),

  get: (id: number) =>
    fetcher<Homework>(`/api/homework/${id}`),

  update: (id: number, data: { title?: string; content?: string; video_bvid?: string; deadline?: string }) =>
    fetcher<Homework>(`/api/homework/${id}`, { method: 'PUT', body: JSON.stringify(data) }),

  delete: (id: number) =>
    fetcher<void>(`/api/homework/${id}`, { method: 'DELETE' }),
};

// Submission API
export const submissionApi = {
  submit: (homeworkId: number, data: { content: string }) =>
    fetcher<HomeworkSubmission>(`/api/homework/${homeworkId}/submit`, { method: 'POST', body: JSON.stringify(data) }),

  listByHomework: (homeworkId: number) =>
    fetcher<HomeworkSubmission[]>(`/api/homework/${homeworkId}/submissions`),

  get: (id: number) =>
    fetcher<HomeworkSubmission>(`/api/submissions/${id}`),

  correct: (id: number, data: { score: number; correction: string }) =>
    fetcher<HomeworkSubmission>(`/api/submissions/${id}/correct`, { method: 'PUT', body: JSON.stringify(data) }),

  revise: (id: number, data: { content: string }) =>
    fetcher<HomeworkSubmission>(`/api/submissions/${id}/revise`, { method: 'POST', body: JSON.stringify(data) }),
};

// Reminder API
export const reminderApi = {
  create: (homeworkId: number, data: { remind_at: string }) =>
    fetcher<ReviewReminder>(`/api/homework/${homeworkId}/reminders`, { method: 'POST', body: JSON.stringify(data) }),

  list: () =>
    fetcher<ReviewReminder[]>('/api/reminders'),

  delete: (id: number) =>
    fetcher<void>(`/api/reminders/${id}`, { method: 'DELETE' }),
};

// Upload API
export const uploadApi = {
  upload: async (file: File): Promise<{ file_url: string }> => {
    const token = typeof window !== 'undefined' ? localStorage.getItem('token') : null;

    const formData = new FormData();
    formData.append('file', file);

    const res = await fetch(`${BASE_URL}/api/upload`, {
      method: 'POST',
      body: formData,
      headers: {
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
    });

    if (!res.ok) {
      throw new Error('Upload failed');
    }

    return res.json();
  },
};
