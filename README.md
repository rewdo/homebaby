# 宝贝家庭 · 家庭亲子展示平台

## 功能
- 🌟 **好习惯管理** — 绿色模块，每日打卡，累计天数追踪
- 💪 **坏习惯改正** — 红色模块，连续7天未出现自动标记改正
- 📋 **待办事项** — 橙色模块，带截止时间标签
- 💜 **我的愿望** — 紫色模块，前置要求满足自动提醒
- 👧 **多孩子支持** — 独立档案，独立数据
- ⭐ **积分奖励** — 完成任务自动加分，可兑换奖励
- 🎨 **AI 简笔画** — 输入内容自动生成多款备选
- 📱 **手机管理端** — 响应式 Web，PWA 可添加到桌面
- 📺 **电视大屏端** — 全屏展示，3米可辨，自动刷新

## 技术栈
- **后端**: Python Flask + SQLAlchemy + MySQL
- **前端 TV 端**: 原生 HTML/CSS/JS，适配大屏
- **前端管理端**: 响应式 SPA，移动端优化
- **实时同步**: 短轮询（3秒），电视浏览器兼容
- **AI 简笔画**: Pollinations.ai 免费 API

## 部署

```bash
cd backend
cp .env.example .env
# 编辑 .env 填入数据库密码
mysql -u root -p < init_db.sql

# 开发
python app.py

# 生产
gunicorn -w 4 -b 127.0.0.1:5002 app:app
```

Nginx 配置 homebaby.yiouxiaozhan.top 反向代理到 127.0.0.1:5002。

## 域名
- TV 展示：`https://homebaby.yiouxiaozhan.top/tv`
- 管理端：`https://homebaby.yiouxiaozhan.top/admin`
