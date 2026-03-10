'use client';

import React, { useEffect, useState } from 'react';
import { Card, Button, List, Spin, message, Modal, Form, Input, InputNumber, Space, Typography } from 'antd';
import { PlusOutlined, TeamOutlined, EnterOutlined } from '@ant-design/icons';
import { classApi } from '@/lib/api';
import { Class } from '@/types';
import Link from 'next/link';
import { useRouter } from 'next/navigation';

const { Title, Text } = Typography;

export default function ClassListPage() {
  const [classes, setClasses] = useState<Class[]>([]);
  const [loading, setLoading] = useState(true);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [isJoinModalOpen, setIsJoinModalOpen] = useState(false);
  const [form] = Form.useForm();
  const [joinForm] = Form.useForm();
  const router = useRouter();

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token) {
      router.push('/login');
      return;
    }
    fetchClasses();
  }, [router]);

  const fetchClasses = async () => {
    try {
      const data = await classApi.list();
      setClasses(data);
    } catch (error: any) {
      message.error(error.message || '获取班级列表失败');
    } finally {
      setLoading(false);
    }
  };

  const handleCreate = async (values: { name: string; description?: string; invite_code: string }) => {
    try {
      await classApi.create(values);
      message.success('创建班级成功');
      setIsModalOpen(false);
      form.resetFields();
      fetchClasses();
    } catch (error: any) {
      message.error(error.message || '创建班级失败');
    }
  };

  const handleJoin = async (values: { invite_code: string }) => {
    try {
      await classApi.join(values.invite_code);
      message.success('加入班级成功');
      setIsJoinModalOpen(false);
      joinForm.resetFields();
      fetchClasses();
    } catch (error: any) {
      message.error(error.message || '加入班级失败，请检查邀请码');
    }
  };

  return (
    <div>
      <div style={{ marginBottom: 24, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Title level={2} style={{ margin: 0 }}>我的班级</Title>
        <Space>
          <Button
            type="primary"
            icon={<EnterOutlined />}
            onClick={() => setIsJoinModalOpen(true)}
          >
            加入班级
          </Button>
          <Button
            type="primary"
            icon={<PlusOutlined />}
            onClick={() => setIsModalOpen(true)}
          >
            创建班级
          </Button>
        </Space>
      </div>

      {loading ? (
        <div style={{ textAlign: 'center', padding: '50px' }}>
          <Spin size="large" />
        </div>
      ) : classes.length === 0 ? (
        <Card>
          <div style={{ textAlign: 'center', padding: '40px' }}>
            <TeamOutlined style={{ fontSize: '48px', color: '#ccc', marginBottom: 16 }} />
            <div>
              <Text type="secondary">暂无班级</Text>
            </div>
            <div style={{ marginTop: 16 }}>
              <Button type="primary" onClick={() => setIsModalOpen(true)}>
                创建第一个班级
              </Button>
            </div>
          </div>
        </Card>
      ) : (
        <List
          grid={{ gutter: 16, xs: 1, sm: 2, md: 3, lg: 4 }}
          dataSource={classes}
          renderItem={(item) => (
            <List.Item>
              <Link href={`/classes/${item.id}`} style={{ textDecoration: 'none' }}>
                <Card
                  hoverable
                  title={item.name}
                  extra={<span style={{ color: '#1890ff' }}>查看</span>}
                >
                  <Text type="secondary" ellipsis={{ rows: 2 }}>
                    {item.description || '暂无描述'}
                  </Text>
                  <div style={{ marginTop: 8 }}>
                    <Text type="secondary" style={{ fontSize: '12px' }}>
                      创建于: {new Date(item.created_at).toLocaleDateString()}
                    </Text>
                  </div>
                </Card>
              </Link>
            </List.Item>
          )}
        />
      )}

      {/* 创建班级弹窗 */}
      <Modal
        title="创建班级"
        open={isModalOpen}
        onOk={() => form.submit()}
        onCancel={() => {
          setIsModalOpen(false);
          form.resetFields();
        }}
        okText="创建"
        cancelText="取消"
      >
        <Form form={form} onFinish={handleCreate} layout="vertical">
          <Form.Item
            name="name"
            label="班级名称"
            rules={[{ required: true, message: '请输入班级名称' }]}
          >
            <Input placeholder="例如：高一三班英语" />
          </Form.Item>
          <Form.Item
            name="description"
            label="班级描述"
          >
            <Input.TextArea rows={3} placeholder="可选的班级描述" />
          </Form.Item>
          <Form.Item
            name="invite_code"
            label="邀请码"
            rules={[{ required: true, message: '请输入邀请码' }]}
          >
            <Input placeholder="例如：MATH2024" />
          </Form.Item>
        </Form>
      </Modal>

      {/* 加入班级弹窗 */}
      <Modal
        title="加入班级"
        open={isJoinModalOpen}
        onOk={() => joinForm.submit()}
        onCancel={() => {
          setIsJoinModalOpen(false);
          joinForm.resetFields();
        }}
        okText="加入"
        cancelText="取消"
      >
        <Form form={joinForm} onFinish={handleJoin} layout="vertical">
          <Form.Item
            name="invite_code"
            label="邀请码"
            rules={[{ required: true, message: '请输入邀请码' }]}
          >
            <Input placeholder="请输入班级邀请码" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
