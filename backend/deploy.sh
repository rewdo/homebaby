#!/bin/bash
# 宝贝家庭 - Linux 部署脚本（CentOS 7 / Ubuntu 22.04）
# homebaby.yiouxiaozhan.top

set -e

echo "========================================="
echo "  宝贝家庭 - 部署脚本"
echo "========================================="
echo ""

PROJECT_DIR="/var/www/homebaby"
REPO_URL=""

# 检测环境
echo "[1/5] 检测运行环境..."
if ! command -v python3 &> /dev/null; then
    echo "❌ 未安装 Python3"
    exit 1
fi
echo "✅ $(python3 --version)"
if ! command -v nginx &> /dev/null; then
    echo "⚠️  未检测到 Nginx，请先安装"
fi

# 创建项目目录
echo "[2/5] 创建项目目录..."
mkdir -p $PROJECT_DIR
cd $PROJECT_DIR

# 创建虚拟环境
echo "[3/5] 创建虚拟环境..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate

# 安装依赖
echo "[4/5] 安装 Python 依赖..."
pip install -r requirements.txt

# 配置
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "⚠️  请编辑 .env 填写数据库密码"
    echo ""
    echo "   示例密码: $(openssl rand -base64 12)"
    echo ""
    exit 1
fi

# 初始化数据库
echo "[5/5] 初始化数据库..."
echo "   请确保 MySQL 已创建 homebaby 数据库"
echo "   执行: mysql -u root -p homebaby < init_db.sql"
echo ""

# 启动
echo "========================================="
echo "  部署完成!"
echo ""
echo "  开发模式:"
echo "    python app.py"
echo "    http://localhost:5000"
echo ""
echo "  生产模式:"
echo "    gunicorn -w 4 -b 127.0.0.1:5002 app:app"
echo ""
echo "  Nginx 配置参考:"
echo "    server {"
echo "      listen 80;"
echo "      server_name homebaby.yiouxiaozhan.top;"
echo "      location / {"
echo "        proxy_pass http://127.0.0.1:5002;"
echo "        proxy_set_header Host \$host;"
echo "        proxy_set_header X-Real-IP \$remote_addr;"
echo "      }"
echo "      location /static {"
echo "        alias $PROJECT_DIR/static;"
echo "        expires 7d;"
echo "      }"
echo "    }"
echo ""
echo "  SSL (推荐):"
echo "    certbot --nginx -d homebaby.yiouxiaozhan.top"
echo "========================================="
