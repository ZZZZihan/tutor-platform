'use client';

import React, { useEffect, useState } from 'react';
import { Table, Button, Modal, Form, Input, InputNumber, message, Spin, Tag, Typography, Card, Space, Result } from 'antd';
import { homeworkApi, submissionApi } from '@/lib/api';
import { Homework, HomeworkSubmission } from '@/types';
import { useParams } from 'next/navigation';
import dayjs from 'dayjs';

const { Title, Text, Paragraph } = Typography;

export default function TeacherGradingPage() {
  const params = useParams();
  const rawHomeworkId = Array.isArray(params.id) ? params.id[0] : params.id;
  const homeworkId = Number(rawHomeworkId);
  const isValidHomeworkId = Number.isInteger(homeworkId) && homeworkId > 0;

  const [homework, setHomework] = useState<Homework | null>(null);
  const [submissions, setSubmissions] = useState<HomeworkSubmission[]>([]);
  const [loading, setLoading] = useState(true);
  const [correcting, setCorrecting] = useState(false);
  const [selectedSubmission, setSelectedSubmission] = useState<HomeworkSubmission | null>(null);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [correctForm] = Form.useForm();

  const fetchData = async () => {
    try {
      const [hw, subs] = await Promise.all([
        homeworkApi.get(homeworkId),
        submissionApi.listByHomework(homeworkId),
      ]);
      setHomework(hw);
      setSubmissions(subs);
    } catch (error: any) {
      message.error(error.message || '获取提交列表失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (!isValidHomeworkId) {
      setLoading(false);
      return;
    }
    fetchData();
  }, [homeworkId, isValidHomeworkId]);

  const handleCorrect = async (values: { score: number; correction: string }) => {
    if (!selectedSubmission) return;
    setCorrecting(true);
    try {
      await submissionApi.correct(selectedSubmission.id, values);
      message.success('批改成功');
      setIsModalOpen(false);
      correctForm.resetFields();
      setSelectedSubmission(null);
      fetchData();
    } catch (error: any) {
      message.error(error.message || '批改失败');
    } finally {
      setCorrecting(false);
    }
  };

  const openCorrectModal = (submission: HomeworkSubmission) => {
    setSelectedSubmission(submission);
    correctForm.setFieldsValue({
      score: submission.score || 0,
      correction: submission.correction || '',
    });
    setIsModalOpen(true);
  };

  const getStatusTag = (status: string) => {
    const statusMap: Record<string, { color: string; text: string }> = {
      pending: { color: 'gold', text: '待批改' },
      corrected: { color: 'green', text: '已批改' },
      revised: { color: 'blue', text: '已订正' },
    };
    const { color, text } = statusMap[status] || { color: 'default', text: status };
    return <Tag color={color}>{text}</Tag>;
  };

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: '100px' }}>
        <Spin size="large" />
      </div>
    );
  }

  if (!isValidHomeworkId) {
    return (
      <Result
        status="error"
        title="作业不存在"
        subTitle="无效的作业 ID，请返回后重试。"
      />
    );
  }

  const columns = [
    {
      title: '学生',
      dataIndex: ['user', 'full_name'],
      key: 'student',
      width: 150,
    },
    {
      title: '提交内容',
      dataIndex: 'content',
      key: 'content',
      ellipsis: true,
      render: (content: string) => (
        <Paragraph ellipsis={{ rows: 2 }} style={{ margin: 0 }}>
          {content}
        </Paragraph>
      ),
    },
    {
      title: '提交时间',
      dataIndex: 'submitted_at',
      key: 'submitted_at',
      width: 180,
      render: (date: string) => dayjs(date).format('YYYY-MM-DD HH:mm'),
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status: string) => getStatusTag(status),
    },
    {
      title: '成绩',
      dataIndex: 'score',
      key: 'score',
      width: 80,
      render: (score: number | undefined) => (
        score !== undefined ? <Text strong>{score}</Text> : <Text type="secondary">-</Text>
      ),
    },
    {
      title: '操作',
      key: 'action',
      width: 120,
      render: (_: any, record: HomeworkSubmission) => (
        <Button
          type="primary"
          size="small"
          onClick={() => openCorrectModal(record)}
        >
          批改
        </Button>
      ),
    },
  ];

  return (
    <div>
      <Card style={{ marginBottom: 24 }}>
        <Title level={4}>{homework?.title}</Title>
        <Space>
          <Text type="secondary">截止时间：</Text>
          <Text>{dayjs(homework?.deadline).format('YYYY-MM-DD HH:mm')}</Text>
        </Space>
      </Card>

      <Title level={5}>
        提交列表 ({submissions.length})
      </Title>

      {submissions.length === 0 ? (
        <Card>
          <div style={{ textAlign: 'center', padding: '40px' }}>
            <Text type="secondary">暂无学生提交</Text>
          </div>
        </Card>
      ) : (
        <Table
          dataSource={submissions}
          columns={columns}
          rowKey="id"
          pagination={{ pageSize: 10 }}
        />
      )}

      {/* 批改弹窗 */}
      <Modal
        title="批改作业"
        open={isModalOpen}
        onOk={() => correctForm.submit()}
        onCancel={() => {
          setIsModalOpen(false);
          correctForm.resetFields();
          setSelectedSubmission(null);
        }}
        okText="提交批改"
        cancelText="取消"
        width={600}
      >
        {selectedSubmission && (
          <div>
            <Card size="small" style={{ marginBottom: 16, background: '#f5f5f5' }}>
              <Paragraph style={{ margin: 0 }}>
                <strong>学生提交内容：</strong>
                <br />
                {selectedSubmission.content}
              </Paragraph>
              {selectedSubmission.status === 'revised' && selectedSubmission.correction && (
                <div style={{ marginTop: 8 }}>
                  <Text type="secondary">上一轮批改：{selectedSubmission.correction}</Text>
                </div>
              )}
            </Card>

            <Form form={correctForm} onFinish={handleCorrect} layout="vertical">
              <Form.Item
                name="score"
                label="成绩"
                rules={[{ required: true, message: '请输入成绩' }]}
              >
                <InputNumber min={0} max={100} style={{ width: '100%' }} placeholder="0-100" />
              </Form.Item>
              <Form.Item
                name="correction"
                label="批改意见"
              >
                <Input.TextArea rows={4} placeholder="请输入批改意见..." />
              </Form.Item>
            </Form>
          </div>
        )}
      </Modal>
    </div>
  );
}
