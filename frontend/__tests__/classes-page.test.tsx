import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import ClassListPage from '../src/app/classes/page';
import { classApi } from '../src/lib/api';
import { message } from 'antd';

jest.mock('../src/lib/api', () => ({
  classApi: {
    list: jest.fn(),
    create: jest.fn(),
    join: jest.fn(),
  },
}));

const mockClasses = [
  { id: 1, name: '数学班', description: '高一数学', created_at: '2024-01-01' },
];

describe('ClassListPage', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    (classApi.list as jest.Mock).mockResolvedValue(mockClasses);
    (classApi.create as jest.Mock).mockResolvedValue({ id: 2, name: '新班级' });
    (classApi.join as jest.Mock).mockResolvedValue({ id: 1 });
    (message.success as jest.Mock).mockImplementation(() => {});
    (message.error as jest.Mock).mockImplementation(() => {});
  });

  it('renders loading state initially', () => {
    render(<ClassListPage />);
    // Loading spin should be present
    expect(document.querySelector('.ant-spin')).toBeInTheDocument();
  });

  it('renders class list after loading', async () => {
    render(<ClassListPage />);

    await waitFor(() => {
      expect(screen.getByText('数学班')).toBeInTheDocument();
    });
  });

  it('renders empty state when no classes', async () => {
    (classApi.list as jest.Mock).mockResolvedValue([]);

    render(<ClassListPage />);

    await waitFor(() => {
      expect(screen.getByText('暂无班级')).toBeInTheDocument();
    });
  });

  it('opens create modal when clicking create button', async () => {
    render(<ClassListPage />);

    await waitFor(() => {
      expect(screen.getByText('创建班级')).toBeInTheDocument();
    });

    const createBtn = screen.getByText('创建班级');
    createBtn.click();

    await waitFor(() => {
      expect(screen.getByLabelText('班级名称')).toBeInTheDocument();
    });
  });

  it('opens join modal when clicking join button', async () => {
    render(<ClassListPage />);

    await waitFor(() => {
      expect(screen.getByText('加入班级')).toBeInTheDocument();
    });

    const joinBtn = screen.getByText('加入班级');
    joinBtn.click();

    await waitFor(() => {
      expect(screen.getByLabelText('邀请码')).toBeInTheDocument();
    });
  });
});
