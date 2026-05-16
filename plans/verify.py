"""Verify deployment and check SSL"""
import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('8.140.253.161', 22, 'root', 'Br13j,hhrh6!', look_for_keys=False, allow_agent=False)

def run(cmd, timeout=15):
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    rc = stdout.channel.recv_exit_status()
    out = stdout.read().decode('utf-8', errors='replace')
    err = stderr.read().decode('utf-8', errors='replace')
    return rc, out, err

print("=== Verification ===")
rc, out, err = run('curl -s -o /dev/null -w "%{http_code}" http://homebaby.yiouxiaozhan.top/tv', timeout=10)
print(f"TV page HTTP: {out}")

rc, out, err = run('curl -s -o /dev/null -w "%{http_code}" http://homebaby.yiouxiaozhan.top/admin', timeout=10)
print(f"Admin page HTTP: {out}")

rc, out, err = run('curl -s -o /dev/null -w "%{http_code}" http://homebaby.yiouxiaozhan.top/api/health', timeout=10)
print(f"Health API: {out}")

# Check certbot
rc, out, err = run('which certbot 2>&1', timeout=10)
has_certbot = 'certbot' in out
print(f"Certbot: {'available' if has_certbot else 'not installed'}")

if has_certbot:
    print("Issuing SSL cert...")
    rc, out, err = run(
        'certbot --nginx -d homebaby.yiouxiaozhan.top --non-interactive --agree-tos '
        '--email 1181931684@qq.com 2>&1', timeout=30)
    print(out[:500])

rc, out, err = run('curl -s -o /dev/null -w "%{http_code}" https://homebaby.yiouxiaozhan.top/tv 2>&1', timeout=10)
print(f"HTTPS TV page: {out}")

# Test DNS
import socket
try:
    ip = socket.gethostbyname('homebaby.yiouxiaozhan.top')
    print(f"DNS: homebaby.yiouxiaozhan.top -> {ip}")
except:
    print("DNS: NOT RESOLVED - need to configure DNS record")

ssh.close()
