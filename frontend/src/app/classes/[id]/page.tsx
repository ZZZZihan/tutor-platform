'use client';

import React, { useEffect, useState } from 'react';
import { Tabs, List, Button, message, Spin, Table, Modal, Form, Input, DatePicker, Typography, Card, Tag, Space, Popconfirm, Result } from 'antd';
import { PlusOutlined, UserOutlined, FileTextOutlined, DeleteOutlined } from '@ant-design/icons';
import { classApi, homeworkApi } from '@/lib/api';
import { Class, Homework, ClassMember } from '@/types';
import Link from 'next/link';
import { useParams } from 'next/navigation';
import dayjs from 'dayjs';

const { Title, Text, Paragraph } = Typography;

export default function ClassDetailPage() {
  const params = useParams();
  const rawClassId = Array.isArray(params.id) ? params.id[0] : params.id;
  const classId = Number(rawClassId);
  const isValidClassId = Number.isInteger(classId) && classId > 0;

  const [cls, setCls] = useState<Class | null>(null);
  const [homeworks, setHomeworks] = useState<Homework[]>([]);
  const [members, setMembers] = useState<ClassMember[]>([]);
  const [loading, setLoading] = useState(true);
  const [isHomeworkModalOpen, setIsHomeworkModalOpen] = useState(false);
  const [homeworkForm] = Form.useForm();

  const fetchData = async () => {
    try {
      const [clsData, hwData, memberData] = await Promise.all([
        classApi.get(classId),
        homeworkApi.list(classId),
        classApi.listMembers(classId),
      ]);
      setCls(clsData);
      setHomeworks(hwData);
      setMembers(memberData);
    } catch (error: any) {
      message.error(error.message || '获取班级详情失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (!isValidClassId) {
      setLoading(false);
      return;
    }

    fetchData();
  }, [classId, isValidClassId]);

  const handleCreateHomework = async (values: { title: string; content: string; video_bvid?: string; deadline: dayjs.Dayjs }) => {
    try {
      await homeworkApi.create(classId, {
        ...values,
        deadline: values.deadline.toISOString(),
      });
      message.success('布置作业成功');
      setIsHomeworkModalOpen(false);
      homeworkForm.resetFields();
      fetchData();
    } catch (error: any) {
      message.error(error.message || '布置作业失败');
    }
  };

  const handleDeleteHomework = async (homeworkId: number) => {
    try {
      await homeworkApi.delete(homeworkId);
      message.success('删除作业成功');
      fetchData();
    } catch (error: any) {
      message.error(error.message || '删除作业失败');
    }
  };

  const handleRemoveMember = async (userId: number) => {
    try {
      await classApi.removeMember(classId, userId);
      message.success('移除成员成功');
      fetchData();
    } catch (error: any) {
      message.error(error.message || '移除成员失败');
    }
  };

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: '100px' }}>
        <Spin size="large" />
      </div>
    );
  }

  if (!isValidClassId) {
    return (
      <Result
        status="error"
        title="班级不存在"
        subTitle="无效的班级 ID，请返回列表后重试。"
      />
    );
  }

  return (
    <div>
      <Card style={{ marginBottom: 24 }}>
        <Title level={2}>{cls?.name}</Title>
        <Paragraph type="secondary">{cls?.description || '暂无描述'}</Paragraph>
        <Space>
          <Text type="secondary">邀请码: </Text>
          <Text code>{cls?.invite_code}</Text>
        </Space>
      </Card>

      <Tabs defaultActiveKey="homework" size="large">
        <Tabs.TabPane tab={<span><FileTextOutlined />作业列表</span>} key="homework">
          <div style={{ marginBottom: 16 }}>
            <Button type="primary" icon={<PlusOutlined />} onClick={() => setIsHomeworkModalOpen(true)}>
              布置作业
            </Button>
          </div>

          {homeworks.length === 0 ? (
            <Card>
              <div style={{ textAlign: 'center', padding: '40px' }}>
                <FileTextOutlined style={{ fontSize: '48px', color: '#ccc', marginBottom: 16 }} />
                <div><Text type="secondary">暂无作业</Text></div>
              </div>
            </Card>
          ) : (
            <List
              dataSource={homeworks}
              renderItem={(item) => (
                <List.Item
                  actions={[
                    <Link key="submit" href={`/homework/${item.id}`}>查看/提交</Link>,
                    <Link key="correct" href={`/teacher/homework/${item.id}`}>批改</Link>,
                    <Popconfirm
                      key="delete"
                      title="确定删除这个作业吗？"
                      onConfirm={() => handleDeleteHomework(item.id)}
                      okText="确定"
                      cancelText="取消"
                    >
                      <Button type="link" danger icon={<DeleteOutlined />}>删除</Button>
                    </Popconfirm>
                  ]}
                >
                  <List.Item.Meta
                    title={item.title}
                    description={
                      <Space direction="vertical" size={0}>
                        <Text type="secondary">{item.content.substring(0, 100)}...</Text>
                        <Text type="secondary">
                          截止时间: {dayjs(item.deadline).format('YYYY-MM-DD HH:mm')}
                          {dayjs(item.deadline).isBefore(dayjs()) && <Tag color="red" style={{ marginLeft: 8 }}>已截止</Tag>}
                        </Text>
                      </Space>
                    }
                  />
                </List.Item>
              )}
            />
          )}
        </Tabs.TabPane>

        <Tabs.TabPane tab={<span><UserOutlined />成员列表 ({members.length})</span>} key="members">
          <Table
            dataSource={members}
            rowKey="id"
            pagination={false}
            columns={[
              {
                title: '姓名',
                dataIndex: ['user', 'full_name'],
                key: 'name',
              },
              {
                title: '邮箱',
                dataIndex: ['user', 'email'],
                key: 'email',
              },
              {
                title: '角色',
                dataIndex: 'role',
                key: 'role',
                render: (role: string) => {
                  const colorMap: Record<string, string> = {
                    owner: 'gold',
                    admin: 'blue',
                    member: 'default',
                  };
                  const roleMap: Record<string, string> = {
                    owner: '班主任',
                    admin: '管理员',
                    member: '成员',
                  };
                  return <Tag color={colorMap[role]}>{roleMap[role]}</Tag>;
                },
              },
              {
                title: '加入时间',
                dataIndex: 'joined_at',
                key: 'joined_at',
                render: (date: string) => dayjs(date).format('YYYY-MM-DD HH:mm'),
              },
              {
                title: '操作',
                key: 'action',
                render: (_, record) => (
                  record.role !== 'owner' && (
                    <Popconfirm
                      title="确定移除该成员吗？"
                      onConfirm={() => handleRemoveMember(record.user_id)}
                      okText="确定"
                      cancelText="取消"
                    >
                      <Button type="link" danger>移除</Button>
                    </Popconfirm>
                  )
                ),
              },
            ]}
          />
        </Tabs.TabPane>
      </Tabs>

      {/* 布置作业弹窗 */}
      <Modal
        title="布置作业"
        open={isHomeworkModalOpen}
        onOk={() => homeworkForm.submit()}
        onCancel={() => {
          setIsHomeworkModalOpen(false);
          homeworkForm.resetFields();
        }}
        okText="发布"
        cancelText="取消"
        width={600}
      >
        <Form form={homeworkForm} onFinish={handleCreateHomework} layout="vertical">
          <Form.Item
            name="title"
            label="作业标题"
            rules={[{ required: true, message: '请输入作业标题' }]}
          >
            <Input placeholder="例如：第三章课后练习" />
          </Form.Item>
          <Form.Item
            name="content"
            label="作业内容"
            rules={[{ required: true, message: '请输入作业内容' }]}
          >
            <Input.TextArea rows={6} placeholder="请输入作业要求，支持 Markdown" />
          </Form.Item>
          <Form.Item
            name="video_bvid"
            label="B站视频BV号（可选）"
          >
            <Input placeholder="例如：BV1xx411c7mD" />
          </Form.Item>
          <Form.Item
            name="deadline"
            label="截止时间"
            rules={[{ required: true, message: '请选择截止时间' }]}
          >
            <DatePicker showTime style={{ width: '100%' }} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
