'use client';

import { useEffect, useState } from 'react';
import { Form, Input, Button, Card, message, Typography, Avatar } from 'antd';
import { UserOutlined, MailOutlined } from '@ant-design/icons';
import { useRouter } from 'next/navigation';

const { Title } = Typography;

interface User {
  id: number;
  email: string;
  full_name: string;
  roles: string;
  is_active: boolean;
}

export default function ProfilePage() {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [form] = Form.useForm();
  const router = useRouter();

  useEffect(() => {
    const token = localStorage.getItem('token');
    const userStr = localStorage.getItem('user');

    if (!token || !userStr) {
      router.push('/login');
      return;
    }

    try {
      setUser(JSON.parse(userStr));
      form.setFieldsValue(JSON.parse(userStr));
    } catch {
      router.push('/login');
    } finally {
      setLoading(false);
    }
  }, [router, form]);

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    message.success('已退出登录');
    router.push('/login');
  };

  const onFinish = async (values: { full_name: string }) => {
    setSaving(true);
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`http://localhost:8001/api/users/${user?.id}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify(values),
      });

      if (!res.ok) {
        throw new Error('更新失败');
      }

      const updatedUser = { ...user, ...values };
      localStorage.setItem('user', JSON.stringify(updatedUser));
      setUser(updatedUser);
      message.success('更新成功');
    } catch (error) {
      message.error('更新失败');
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return null;
  }

  return (
    <div style={{ maxWidth: 600, margin: '0 auto' }}>
      <Card>
        <div style={{ textAlign: 'center', marginBottom: 24 }}>
          <Avatar size={80} icon={<UserOutlined />} />
          <Title level={3} style={{ marginTop: 16, marginBottom: 4 }}>
            {user?.full_name}
          </Title>
          <span style={{ color: '#666' }}>
            {user?.roles === 'teacher' ? '教师' : user?.roles === 'student' ? '学生' : '管理员'}
          </span>
        </div>

        <Form
          form={form}
          layout="vertical"
          onFinish={onFinish}
          size="large"
        >
          <Form.Item
            name="full_name"
            label="姓名"
            rules={[{ required: true, message: '请输入姓名' }]}
          >
            <Input prefix={<UserOutlined />} />
          </Form.Item>

          <Form.Item
            name="email"
            label="邮箱"
          >
            <Input prefix={<MailOutlined />} disabled />
          </Form.Item>

          <Form.Item>
            <Button type="primary" htmlType="submit" block loading={saving}>
              保存修改
            </Button>
          </Form.Item>

          <Button danger block onClick={handleLogout}>
            退出登录
          </Button>
        </Form>
      </Card>
    </div>
  );
}
