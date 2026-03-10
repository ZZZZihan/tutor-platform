'use client';

import { useEffect, useState } from 'react';
import { List, Card, Button, message, Spin, Typography, Tag, Empty, Popconfirm, DatePicker, Modal, Form, Space, Select } from 'antd';
import { BellOutlined, DeleteOutlined, PlusOutlined } from '@ant-design/icons';
import { classApi, reminderApi, homeworkApi } from '@/lib/api';
import { ReviewReminder, Homework } from '@/types';
import dayjs from 'dayjs';
import { useRouter } from 'next/navigation';

const { Title, Text } = Typography;

export default function RemindersPage() {
  const [reminders, setReminders] = useState<ReviewReminder[]>([]);
  const [loading, setLoading] = useState(true);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [homeworkList, setHomeworkList] = useState<Homework[]>([]);
  const [form] = Form.useForm();
  const [creating, setCreating] = useState(false);
  const router = useRouter();

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token) {
      router.push('/login');
      return;
    }
    fetchReminders();
    fetchHomeworkList();
  }, [router]);

  const fetchReminders = async () => {
    try {
      const data = await reminderApi.list();
      setReminders(data);
    } catch (error: any) {
      message.error(error.message || '获取提醒列表失败');
    } finally {
      setLoading(false);
    }
  };

  const fetchHomeworkList = async () => {
    try {
      const classes = await classApi.list();
      const homeworkByClass = await Promise.all(
        classes.map((cls) => homeworkApi.list(cls.id)),
      );
      const allHomework = homeworkByClass.flat();
      setHomeworkList(allHomework);
    } catch (error: any) {
      message.error(error.message || '获取作业列表失败');
      console.error('Failed to fetch homework list', error);
    }
  };

  const handleCreate = async (values: { homework_id: number; remind_at: dayjs.Dayjs }) => {
    setCreating(true);
    try {
      await reminderApi.create(values.homework_id, {
        remind_at: values.remind_at.toISOString(),
      });
      message.success('设置提醒成功');
      setIsModalOpen(false);
      form.resetFields();
      fetchReminders();
    } catch (error: any) {
      message.error(error.message || '设置提醒失败');
    } finally {
      setCreating(false);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await reminderApi.delete(id);
      message.success('删除提醒成功');
      fetchReminders();
    } catch (error: any) {
      message.error(error.message || '删除提醒失败');
    }
  };

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: '100px' }}>
        <Spin size="large" />
      </div>
    );
  }

  return (
    <div>
      <div style={{ marginBottom: 24, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Title level={2} style={{ margin: 0 }}>我的复习提醒</Title>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => setIsModalOpen(true)}>
          设置提醒
        </Button>
      </div>

      {reminders.length === 0 ? (
        <Card>
          <Empty
            image={<BellOutlined style={{ fontSize: 64, color: '#ccc' }} />}
            description={<Text type="secondary">暂无复习提醒</Text>}
          >
            <Button type="primary" onClick={() => setIsModalOpen(true)}>
              设置第一个提醒
            </Button>
          </Empty>
        </Card>
      ) : (
        <List
          dataSource={reminders}
          renderItem={(item) => (
            <List.Item
              actions={[
                <Popconfirm
                  key="delete"
                  title="确定删除这个提醒吗？"
                  onConfirm={() => handleDelete(item.id)}
                  okText="确定"
                  cancelText="取消"
                >
                  <Button type="link" danger icon={<DeleteOutlined />}>删除</Button>
                </Popconfirm>
              ]}
            >
              <List.Item.Meta
                title={
                  <Space>
                    <Text>{item.homework?.title || `作业 #${item.homework_id}`}</Text>
                    <Tag color={item.is_sent ? 'green' : 'blue'}>
                      {item.is_sent ? '已发送' : '待发送'}
                    </Tag>
                  </Space>
                }
                description={
                  <Space direction="vertical" size={0}>
                    <Text type="secondary">
                      提醒时间: {dayjs(item.remind_at).format('YYYY-MM-DD HH:mm')}
                    </Text>
                  </Space>
                }
              />
            </List.Item>
          )}
        />
      )}

      {/* 设置提醒弹窗 */}
      <Modal
        title="设置复习提醒"
        open={isModalOpen}
        onOk={() => form.submit()}
        onCancel={() => {
          setIsModalOpen(false);
          form.resetFields();
        }}
        okText="设置"
        cancelText="取消"
      >
        <Form form={form} onFinish={handleCreate} layout="vertical">
          <Form.Item
            name="homework_id"
            label="选择作业"
            rules={[{ required: true, message: '请选择作业' }]}
          >
            <Select
              placeholder="请选择作业"
              options={homeworkList.map((hw) => ({
                label: hw.title,
                value: hw.id,
              }))}
              showSearch
              optionFilterProp="label"
              notFoundContent="暂无可选作业"
            />
          </Form.Item>
          <Form.Item
            name="remind_at"
            label="提醒时间"
            rules={[{ required: true, message: '请选择提醒时间' }]}
          >
            <DatePicker showTime style={{ width: '100%' }} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
