# TutorHub - K12辅导平台

## 项目概述
- K12学生（小学、初中、高中）及家长
- 核心功能：课程学习 + 在线辅导 + 题库练习
- 技术栈：Next.js + FastAPI + Ant Design

## 技术架构
```
tutor/
├── frontend/          # Next.js 前端
├── backend/           # FastAPI 后端
```

## 功能模块
- [x] 用户系统（注册/登录/JWT）
- [x] 课程系统
- [x] 在线辅导（老师/预约）
- [ ] 题库系统

## 运行
- 后端: `cd backend && source venv/bin/activate && uvicorn main:app --port 8000`
- 前端: `cd frontend && npm run dev`
