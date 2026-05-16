"""诊断 Flask-SQLAlchemy 导入问题"""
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

print("=== Full import traceback ===")
rc, out, err = run("cd /var/www/homebaby && . venv/bin/activate && python3 -c 'from app import app' 2>&1", timeout=15)
print(out[-2000:])

print("\n=== Flask-SQLAlchemy version ===")
rc, out, err = run("cd /var/www/homebaby && . venv/bin/activate && pip show Flask-SQLAlchemy 2>&1")
print(out[:500])

print("\n=== Python version details ===")
rc, out, err = run("cd /var/www/homebaby && . venv/bin/activate && python3 -c 'import sys; print(sys.version)' 2>&1")
print(out[:200])

ssh.close()
