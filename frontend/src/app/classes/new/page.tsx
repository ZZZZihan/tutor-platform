'use client';

import React, { useEffect, useState } from 'react';
import { Form, Input, Button, message, Card, Typography } from 'antd';
import { useRouter } from 'next/navigation';
import { classApi } from '@/lib/api';

const { Title } = Typography;

export default function NewClassPage() {
  const [form] = Form.useForm();
  const router = useRouter();
  const [loading, setLoading] = useState(false);

  const onFinish = async (values: { name: string; description?: string }) => {
    setLoading(true);
    try {
      await classApi.create(values);
      message.success('创建班级成功');
      router.push('/classes');
    } catch (error: any) {
      message.error(error.message || '创建班级失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ maxWidth: 600, margin: '0 auto' }}>
      <Card>
        <Title level={3} style={{ textAlign: 'center', marginBottom: 24 }}>
          创建新班级
        </Title>
        <Form form={form} onFinish={onFinish} layout="vertical">
          <Form.Item
            name="name"
            label="班级名称"
            rules={[
              { required: true, message: '请输入班级名称' },
              { max: 100, message: '班级名称不能超过100个字符' },
            ]}
          >
            <Input placeholder="例如：高一三班英语" />
          </Form.Item>
          <Form.Item
            name="description"
            label="班级描述"
          >
            <Input.TextArea rows={4} placeholder="可选的班级描述，用于介绍班级情况" />
          </Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit" block loading={loading}>
              创建班级
            </Button>
          </Form.Item>
        </Form>
      </Card>
    </div>
  );
}
