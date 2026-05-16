"""诊断部署问题"""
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

print("=== Error logs ===")
rc, out, err = run("cat /var/www/homebaby/logs/app.error.log 2>/dev/null | tail -30")
print(out[-1000:] if out else "(empty)")

print("\n=== App logs ===")
rc, out, err = run("cat /var/www/homebaby/logs/app.log 2>/dev/null | tail -30")
print(out[-1000:] if out else "(empty)")

print("\n=== Python import test ===")
rc, out, err = run("cd /var/www/homebaby && . venv/bin/activate && python3 -c 'from app import app; print(\"Import OK\", app.secret_key[:10])' 2>&1", timeout=15)
print(out[:500])
print(err[:500])

print("\n=== File list ===")
rc, out, err = run("ls -la /var/www/homebaby/")
print(out[:500])

print("\n=== Python version ===")
rc, out, err = run("cd /var/www/homebaby && . venv/bin/activate && python3 --version && pip show flask 2>&1")
print(out[:500])

ssh.close()
