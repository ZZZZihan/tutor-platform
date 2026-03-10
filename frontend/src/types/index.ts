// Tutor Platform Types

// User
export interface User {
  id: number;
  email: string;
  full_name: string;
  role: 'student' | 'teacher' | 'admin';
  is_active: boolean;
}

// Class
export interface Class {
  id: number;
  name: string;
  description: string;
  teacher_id: number;
  invite_code?: string;
  created_at: string;
}

export interface ClassMember {
  id: number;
  class_id: number;
  user_id: number;
  role: 'owner' | 'admin' | 'member';
  joined_at: string;
  user?: User;
}

// Homework
export interface Homework {
  id: number;
  class_id: number;
  title: string;
  content: string;
  video_bvid?: string;
  deadline: string;
  created_at: string;
  attachments?: HomeworkAttachment[];
}

export interface HomeworkAttachment {
  id: number;
  homework_id: number;
  file_name: string;
  file_url: string;
  file_type: string;
}

// Submission
export type SubmissionStatus = 'pending' | 'corrected' | 'revised';

export interface HomeworkSubmission {
  id: number;
  homework_id: number;
  student_id: number;
  content: string;
  attachments?: SubmissionAttachment[];
  status: SubmissionStatus;
  score?: number;
  correction?: string;
  submitted_at: string;
  corrected_at?: string;
  user?: User;
}

export interface SubmissionAttachment {
  file_name: string;
  file_url: string;
  file_type: string;
}

// Reminder
export interface ReviewReminder {
  id: number;
  homework_id: number;
  user_id: number;
  remind_at: string;
  is_sent: boolean;
  homework?: Homework;
}

// API Response types
export interface ApiResponse<T> {
  data: T;
  message?: string;
}
