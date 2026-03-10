import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import HomeworkDetailPage from '../src/app/homework/[id]/page';
import { homeworkApi, submissionApi } from '../src/lib/api';
import { message } from 'antd';

jest.mock('../src/lib/api', () => ({
  homeworkApi: {
    get: jest.fn(),
  },
  submissionApi: {
    listByHomework: jest.fn(),
    submit: jest.fn(),
    revise: jest.fn(),
  },
}));

const mockHomework = {
  id: 1,
  title: '课后作业 1',
  content: '请完成练习册 P10',
  deadline: '2099-12-31T23:59:59Z',
  video_bvid: 'BV123456',
  class_id: 1,
};

describe('HomeworkDetailPage', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    (homeworkApi.get as jest.Mock).mockResolvedValue(mockHomework);
    (submissionApi.listByHomework as jest.Mock).mockResolvedValue([]);
    (submissionApi.submit as jest.Mock).mockResolvedValue({ id: 1, status: 'pending' });
    (message.success as jest.Mock).mockImplementation(() => {});
    (message.error as jest.Mock).mockImplementation(() => {});
  });

  it('renders homework title', async () => {
    render(<HomeworkDetailPage />);

    await waitFor(() => {
      expect(screen.getByText('课后作业 1')).toBeInTheDocument();
    });
  });

  it('renders homework content', async () => {
    render(<HomeworkDetailPage />);

    await waitFor(() => {
      expect(screen.getByText('请完成练习册 P10')).toBeInTheDocument();
    });
  });

  it('renders video bvid when present', async () => {
    render(<HomeworkDetailPage />);

    await waitFor(() => {
      expect(screen.getByText('BV123456')).toBeInTheDocument();
    });
  });

  it('shows submit form when no submission', async () => {
    render(<HomeworkDetailPage />);

    await waitFor(() => {
      expect(screen.getByLabelText('提交内容')).toBeInTheDocument();
    });
  });

  it('shows expired message when deadline passed', async () => {
    const expiredHomework = { ...mockHomework, deadline: '2020-01-01T00:00:00Z' };
    (homeworkApi.get as jest.Mock).mockResolvedValue(expiredHomework);

    render(<HomeworkDetailPage />);

    await waitFor(() => {
      expect(screen.getByText('已截止')).toBeInTheDocument();
    });
  });
});
