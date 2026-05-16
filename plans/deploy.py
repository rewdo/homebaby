"""
宝贝家庭 - 自动化部署脚本
通过 SSH 将项目部署到 8.140.253.161
"""
import os
import sys
import stat
import paramiko

# Fix Windows GBK encoding issue
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# ===== Config =====
HOST = '8.140.253.161'
PORT = 22
USER = 'root'
PASSWORD = 'Br13j,hhrh6!'
DB_PASSWORD = 'c07a13ab48d414e6'

LOCAL_BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'backend'))
REMOTE_DIR = '/var/www/homebaby'
DOMAIN = 'homebaby.yiouxiaozhan.top'

# ===== SSH =====
def connect_ssh():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    print(f"[SSH] Connecting {HOST}:{PORT} ...")
    client.connect(HOST, PORT, USER, PASSWORD, look_for_keys=False, allow_agent=False)
    print("[OK] SSH connected")
    return client

def run(client, cmd, sudo=False, timeout=30):
    if sudo:
        cmd = f"echo '{PASSWORD}' | sudo -S {cmd}"
    stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    exit_code = stdout.channel.recv_exit_status()
    out = stdout.read().decode('utf-8', errors='replace').strip()
    err = stderr.read().decode('utf-8', errors='replace').strip()
    if out: 
        for line in out.split('\n')[:5]:
            print(f"  {line}")
    if err and exit_code != 0:
        for line in err.split('\n')[:3]:
            print(f"  [ERR] {line}")
    return exit_code, out, err

def sftp_upload_dir(sftp, local_dir, remote_dir):
    for item in os.listdir(local_dir):
        if item.startswith('.') or item == '__pycache__' or item == 'venv':
            continue
        local_path = os.path.join(local_dir, item)
        remote_path = f"{remote_dir}/{item}"
        if os.path.isfile(local_path):
            sftp.put(local_path, remote_path)
            print(f"  [FILE] {item}")
        elif os.path.isdir(local_path):
            try:
                sftp.stat(remote_path)
            except FileNotFoundError:
                sftp.mkdir(remote_path)
            sftp_upload_dir(sftp, local_path, remote_path)

# ===== Deploy =====
def deploy():
    client = connect_ssh()
    sftp = client.open_sftp()

    print("\n" + "="*50)
    print("  HomeBaby Auto Deploy")
    print("="*50)

    # Step 1: Create remote dirs
    print("\n[1/6] Creating remote directories...")
    run(client, f"mkdir -p {REMOTE_DIR}/logs")

    # Step 2: Upload files
    print("\n[2/6] Uploading code files...")
    sftp_upload_dir(sftp, LOCAL_BACKEND, REMOTE_DIR)

    # Step 3: Write .env
    print("\n[3/6] Writing .env config...")
    env_content = f"""SECRET_KEY=homebaby-{os.urandom(16).hex()}
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD={DB_PASSWORD}
DB_NAME=homebaby
AI_ILLUSTRATION_API=https://image.pollinations.ai/prompt/
AI_API_KEY=
"""
    with sftp.open(f"{REMOTE_DIR}/.env", 'w') as f:
        f.write(env_content)

    # Step 4: Create database
    print("\n[4/6] Initializing database...")
    rc, _, _ = run(client, 
        f"mysql -u root -p'{DB_PASSWORD}' -e 'CREATE DATABASE IF NOT EXISTS homebaby DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;'",
        timeout=15)
    rc, _, _ = run(client, 
        f"mysql -u root -p'{DB_PASSWORD}' homebaby < {REMOTE_DIR}/init_db.sql",
        timeout=30)

    # Step 5: Install Python deps
    print("\n[5/6] Installing Python dependencies...")
    rc, out, _ = run(client, "python3 --version", timeout=10)
    run(client, f"cd {REMOTE_DIR} && python3 -m venv venv", timeout=15)
    rc, out, err = run(client, 
        f"cd {REMOTE_DIR} && source venv/bin/activate && pip install -r requirements.txt",
        timeout=180)
    if rc != 0:
        print(f"[WARN] pip install exit code: {rc}")

    # Step 6: Nginx + systemd
    print("\n[6/6] Configuring Nginx and services...")
    
    # Write nginx config via root shell (sftp can't write to /etc)
    nginx_cmd = f"""cat > /etc/nginx/conf.d/{DOMAIN}.conf << 'NGINX_EOF'
server {{
    listen 80;
    server_name {DOMAIN};
    client_max_body_size 10M;

    location / {{
        proxy_pass http://127.0.0.1:5002;
        proxy_set_header Host $$host;
        proxy_set_header X-Real-IP $$remote_addr;
        proxy_set_header X-Forwarded-For $$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $$scheme;
        proxy_read_timeout 30s;
    }}

    location /static {{
        alias {REMOTE_DIR}/static;
        expires 7d;
        add_header Cache-Control "public, immutable";
    }}
}}
NGINX_EOF
"""
    run(client, nginx_cmd, sudo=True, timeout=15)
    run(client, "nginx -t", sudo=True, timeout=10)
    run(client, "nginx -s reload", sudo=True, timeout=10)

    # systemd service
    service_cmd = f"""cat > /etc/systemd/system/homebaby.service << 'SERVICE_EOF'
[Unit]
Description=HomeBaby Flask App
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory={REMOTE_DIR}
Environment=PATH={REMOTE_DIR}/venv/bin
ExecStart={REMOTE_DIR}/venv/bin/gunicorn -w 4 -b 127.0.0.1:5002 app:app
Restart=always
RestartSec=5
StandardOutput=append:{REMOTE_DIR}/logs/app.log
StandardError=append:{REMOTE_DIR}/logs/app.error.log

[Install]
WantedBy=multi-user.target
SERVICE_EOF
"""
    run(client, service_cmd, sudo=True, timeout=15)
    run(client, "systemctl daemon-reload", sudo=True, timeout=10)
    run(client, "systemctl enable homebaby", sudo=True, timeout=10)
    run(client, "systemctl restart homebaby", sudo=True, timeout=10)

    # Verify
    print("\n[VERIFY] Checking health endpoint...")
    rc, out, _ = run(client, "curl -s http://127.0.0.1:5002/api/health", timeout=10)
    print(f"  Health: {out[:200] if out else 'TIMEOUT'}")

    print(f"\n[DONE] Deployment complete!")
    print(f"  TV:    http://{DOMAIN}/tv")
    print(f"  Admin: http://{DOMAIN}/admin")
    print(f"  SSL:   certbot --nginx -d {DOMAIN}")

    sftp.close()
    client.close()


if __name__ == '__main__':
    deploy()
