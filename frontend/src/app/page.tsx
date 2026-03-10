'use client';

import { useEffect, useState } from 'react';
import { Card, Spin } from 'antd';
import { TeamOutlined } from '@ant-design/icons';
import Link from 'next/link';
import { useRouter } from 'next/navigation';

export default function HomePage() {
  const [loading, setLoading] = useState(true);
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const router = useRouter();

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token) {
      // Not logged in, redirect to login after loading
    }
    setIsLoggedIn(!!token);
    setLoading(false);
  }, []);

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: '100px' }}>
        <Spin size="large" />
      </div>
    );
  }

  if (!isLoggedIn) {
    router.push('/login');
    return null;
  }

  return (
    <div style={{ textAlign: 'center', padding: '50px' }}>
      <TeamOutlined style={{ fontSize: '64px', color: '#1890ff', marginBottom: 24 }} />
      <h1>欢迎使用 Tutor 平台</h1>
      <p style={{ marginBottom: 24 }}>请选择功能：</p>
      <div style={{ display: 'flex', gap: 16, justifyContent: 'center' }}>
        <Link href="/classes">
          <Card hoverable style={{ width: 200 }}>
            <h3>我的班级</h3>
            <p>查看和管理班级</p>
          </Card>
        </Link>
        <Link href="/reminders">
          <Card hoverable style={{ width: 200 }}>
            <h3>复习提醒</h3>
            <p>设置作业复习提醒</p>
          </Card>
        </Link>
      </div>
    </div>
  );
}
