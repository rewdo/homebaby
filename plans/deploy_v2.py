"""
宝贝家庭 - 部署脚本 v2
修正版：支持 宝塔面板 Nginx 路径 + CentOS 7
"""
import paramiko
import time
import os

HOST = '8.140.253.161'
PORT = 22
USER = 'root'
PASSWORD = 'Br13j,hhrh6!'
DB_PASSWORD = 'c07a13ab48d414e6'
REMOTE_DIR = '/var/www/homebaby'
DOMAIN = 'homebaby.yiouxiaozhan.top'

def run(ssh, cmd, timeout=30):
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    exit_code = stdout.channel.recv_exit_status()
    out = stdout.read().decode('utf-8', errors='replace').strip()
    err = stderr.read().decode('utf-8', errors='replace').strip()
    return exit_code, out, err

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, PORT, USER, PASSWORD, look_for_keys=False, allow_agent=False)
print("[OK] SSH connected")

# 1. Install Python deps
print("[1/3] Installing Python dependencies...")
rc, out, err = run(ssh,
    'cd /var/www/homebaby && . venv/bin/activate && '
    'pip install Flask==2.3.3 Flask-SQLAlchemy==2.5.1 Flask-CORS==4.0.1 '
    'PyMySQL==1.1.1 requests==2.32.3 gunicorn==23.0.0 python-dotenv==1.0.1 '
    'APScheduler==3.10.4 Werkzeug==2.3.8 2>&1',
    timeout=180)
print(out[-300:] if len(out) > 300 else out)
print(err[-200:] if err else '')

# 2. Init database
print("[2/3] Initializing database...")
rc, out, err = run(ssh,
    "mysql -u root -p'" + DB_PASSWORD + "' homebaby < /var/www/homebaby/init_db.sql",
    timeout=30)
if rc != 0:
    print("DB init maybe failed:", err[:200])
else:
    print("DB initialized")

# 3. Nginx + systemd
print("[3/3] Configuring services...")

# Nginx config via heredoc
nginx_cmd = (
    "cat > /www/server/panel/vhost/nginx/" + DOMAIN + ".conf << 'NGXEOF'\n"
    "server {\n"
    "    listen 80;\n"
    "    server_name " + DOMAIN + ";\n"
    "    client_max_body_size 10M;\n"
    "    location / {\n"
    "        proxy_pass http://127.0.0.1:5002;\n"
    "        proxy_set_header Host $host;\n"
    "        proxy_set_header X-Real-IP $remote_addr;\n"
    "        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\n"
    "        proxy_set_header X-Forwarded-Proto $scheme;\n"
    "        proxy_read_timeout 30s;\n"
    "    }\n"
    "    location /static {\n"
    "        alias /var/www/homebaby/static;\n"
    "        expires 7d;\n"
    "        add_header Cache-Control \"public, immutable\";\n"
    "    }\n"
    "}\n"
    "NGXEOF\n"
)
rc, out, err = run(ssh, nginx_cmd, timeout=10)
print("Nginx config written")

rc, out, err = run(ssh, "nginx -t 2>&1 && nginx -s reload 2>&1", timeout=10)
print("Nginx:", out[:200])

# Systemd service
svc_cmd = (
    "cat > /etc/systemd/system/homebaby.service << 'SVCEOF'\n"
    "[Unit]\n"
    "Description=HomeBaby Flask App\n"
    "After=network.target\n\n"
    "[Service]\n"
    "Type=simple\n"
    "User=root\n"
    "WorkingDirectory=/var/www/homebaby\n"
    "Environment=PATH=/var/www/homebaby/venv/bin\n"
    "ExecStart=/var/www/homebaby/venv/bin/gunicorn -w 4 -b 127.0.0.1:5002 app:app\n"
    "Restart=always\n"
    "RestartSec=5\n"
    "StandardOutput=append:/var/www/homebaby/logs/app.log\n"
    "StandardError=append:/var/www/homebaby/logs/app.error.log\n\n"
    "[Install]\n"
    "WantedBy=multi-user.target\n"
    "SVCEOF\n"
)
rc, out, err = run(ssh, svc_cmd, timeout=10)
rc, out, err = run(ssh, "systemctl daemon-reload && systemctl enable homebaby && systemctl restart homebaby 2>&1", timeout=15)
print("Service:", out[:200])

time.sleep(3)

# Verify
rc, out, err = run(ssh, "curl -s http://127.0.0.1:5002/api/health", timeout=10)
print("Health:", out[:100])

rc, out, err = run(ssh, "systemctl status homebaby 2>&1 | head -15", timeout=10)
print("Status:", out[:400])

ssh.close()
print("Done!")
