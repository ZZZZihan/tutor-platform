'use client';

import { useEffect, useState } from 'react';
import { Card, Button, Form, Input, message, Spin, Descriptions, Tag, Typography, Space, Divider, Result } from 'antd';
import { homeworkApi, submissionApi } from '@/lib/api';
import { Homework, HomeworkSubmission } from '@/types';
import { useParams } from 'next/navigation';
import dayjs from 'dayjs';

const { Title, Text, Paragraph } = Typography;

function getCurrentUserId(): number | null {
  if (typeof window === 'undefined') {
    return null;
  }

  const token = localStorage.getItem('token');
  if (!token) {
    return null;
  }

  try {
    const [, payload] = token.split('.');
    if (!payload) {
      return null;
    }

    const normalizedPayload = payload
      .replace(/-/g, '+')
      .replace(/_/g, '/')
      .padEnd(Math.ceil(payload.length / 4) * 4, '=');
    const decodedPayload = JSON.parse(window.atob(normalizedPayload));
    const userId = Number(decodedPayload.sub);

    return Number.isNaN(userId) ? null : userId;
  } catch {
    return null;
  }
}

export default function HomeworkDetailPage() {
  const params = useParams();
  const rawHomeworkId = Array.isArray(params.id) ? params.id[0] : params.id;
  const homeworkId = Number(rawHomeworkId);
  const isValidHomeworkId = Number.isInteger(homeworkId) && homeworkId > 0;

  const [homework, setHomework] = useState<Homework | null>(null);
  const [submission, setSubmission] = useState<HomeworkSubmission | null>(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [form] = Form.useForm();

  const fetchData = async () => {
    try {
      const hw = await homeworkApi.get(homeworkId);
      setHomework(hw);

      const subs = await submissionApi.listByHomework(homeworkId);
      const currentUserId = getCurrentUserId();
      const mySubmission = currentUserId === null
        ? null
        : subs.find((item) => item.student_id === currentUserId) || null;

      setSubmission(mySubmission);
    } catch (error: any) {
      message.error(error.message || '获取作业详情失败');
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

  const handleSubmit = async (values: { content: string }) => {
    setSubmitting(true);
    try {
      const result = await submissionApi.submit(homeworkId, values);
      message.success('提交作业成功');
      setSubmission(result);
      fetchData();
    } catch (error: any) {
      message.error(error.message || '提交作业失败');
    } finally {
      setSubmitting(false);
    }
  };

  const handleRevise = async (values: { content: string }) => {
    if (!submission) return;
    setSubmitting(true);
    try {
      const result = await submissionApi.revise(submission.id, values);
      message.success('提交订正成功');
      setSubmission(result);
      fetchData();
    } catch (error: any) {
      message.error(error.message || '提交订正失败');
    } finally {
      setSubmitting(false);
    }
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
        subTitle="无效的作业 ID，请返回列表后重试。"
      />
    );
  }

  const isExpired = homework && dayjs(homework.deadline).isBefore(dayjs());
  const statusColor = submission?.status === 'corrected' ? 'green' : submission?.status === 'revised' ? 'blue' : 'gold';
  const statusText = submission?.status === 'corrected' ? '已批改' : submission?.status === 'revised' ? '已订正' : '待批改';

  return (
    <div>
      <Card title={homework?.title} style={{ marginBottom: 24 }}>
        <Descriptions column={1} bordered size="small">
          <Descriptions.Item label="作业内容">
            <Paragraph style={{ whiteSpace: 'pre-wrap', margin: 0 }}>
              {homework?.content}
            </Paragraph>
          </Descriptions.Item>
          <Descriptions.Item label="截止时间">
            <Space>
              <Text>{dayjs(homework?.deadline).format('YYYY-MM-DD HH:mm')}</Text>
              {isExpired && <Tag color="red">已截止</Tag>}
            </Space>
          </Descriptions.Item>
          {homework?.video_bvid && (
            <Descriptions.Item label="B站视频">
              <iframe
                src={`//player.bilibili.com/player.html?bvid=${homework.video_bvid}&page=1`}
                style={{ width: '100%', height: 400 }}
                scrolling="no"
                frameBorder="no"
                allowFullScreen
              />
              <a href={`https://www.bilibili.com/video/${homework.video_bvid}`} target="_blank" rel="noopener noreferrer" style={{ marginTop: 8, display: 'block' }}>
                在B站观看 →
              </a>
            </Descriptions.Item>
          )}
          {homework?.attachments && homework.attachments.length > 0 && (
            <Descriptions.Item label="附件">
              <Space direction="vertical">
                {homework.attachments.map((att) => (
                  <a key={att.id} href={att.file_url} target="_blank" rel="noopener noreferrer">
                    {att.file_name}
                  </a>
                ))}
              </Space>
            </Descriptions.Item>
          )}
        </Descriptions>
      </Card>

      <Card
        title={
          <Space>
            <span>我的提交</span>
            {submission && <Tag color={statusColor}>{statusText}</Tag>}
          </Space>
        }
      >
        {submission ? (
          <div>
            <Descriptions column={1} bordered size="small">
              <Descriptions.Item label="提交内容">
                <Paragraph style={{ whiteSpace: 'pre-wrap', margin: 0 }}>
                  {submission.content}
                </Paragraph>
              </Descriptions.Item>
              <Descriptions.Item label="提交时间">
                {dayjs(submission.submitted_at).format('YYYY-MM-DD HH:mm')}
              </Descriptions.Item>
              {submission.score !== undefined && (
                <Descriptions.Item label="成绩">
                  <Text strong style={{ fontSize: '18px', color: '#1890ff' }}>
                    {submission.score} 分
                  </Text>
                </Descriptions.Item>
              )}
              {submission.correction && (
                <Descriptions.Item label="老师批改">
                  <Paragraph type="secondary" style={{ margin: 0 }}>
                    {submission.correction}
                  </Paragraph>
                </Descriptions.Item>
              )}
            </Descriptions>

            {submission.status === 'corrected' && !isExpired && (
              <>
                <Divider />
                <Title level={5}>提交订正</Title>
                <Form
                  form={form}
                  onFinish={handleRevise}
                  layout="vertical"
                >
                  <Form.Item
                    name="content"
                    label="订正内容"
                    rules={[{ required: true, message: '请输入订正内容' }]}
                  >
                    <Input.TextArea rows={6} placeholder="请输入订正后的答案..." />
                  </Form.Item>
                  <Button type="primary" htmlType="submit" loading={submitting}>
                    提交订正
                  </Button>
                </Form>
              </>
            )}
          </div>
        ) : (
          <div>
            {isExpired ? (
              <Card type="inner" style={{ background: '#fff1f0' }}>
                <Text type="danger">已超过截止时间，无法提交作业</Text>
              </Card>
            ) : (
              <Form form={form} onFinish={handleSubmit} layout="vertical">
                <Form.Item
                  name="content"
                  label="提交内容"
                  rules={[{ required: true, message: '请输入作业答案' }]}
                >
                  <Input.TextArea rows={8} placeholder="请输入你的作业答案..." />
                </Form.Item>
                <Button type="primary" htmlType="submit" loading={submitting}>
                  提交作业
                </Button>
              </Form>
            )}
          </div>
        )}
      </Card>
    </div>
  );
}
