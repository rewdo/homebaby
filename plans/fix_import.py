"""Fix SQLAlchemy compatibility issue"""
import paramiko
import time

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('8.140.253.161', 22, 'root', 'Br13j,hhrh6!', look_for_keys=False, allow_agent=False)

def run(cmd, timeout=30):
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    rc = stdout.channel.recv_exit_status()
    out = stdout.read().decode('utf-8', errors='replace')
    err = stderr.read().decode('utf-8', errors='replace')
    return rc, out, err

print("Step 1: Install SQLAlchemy 1.4.x...")
rc, out, err = run(
    ". /var/www/homebaby/venv/bin/activate && "
    "pip install SQLAlchemy==1.4.52 2>&1 | tail -5", timeout=60)
print(out[-300:])

print("\nStep 2: Test import...")
rc, out, err = run(
    "cd /var/www/homebaby && . venv/bin/activate && "
    "python3 -c 'from app import app; print(\"IMPORT OK\")' 2>&1", timeout=15)
print(out)
if err:
    print("ERR:", err)

if "IMPORT OK" in out:
    print("\nStep 3: Restart service...")
    rc, out, err = run("systemctl restart homebaby 2>&1", timeout=10)
    time.sleep(3)
    rc, out, err = run("curl -s http://127.0.0.1:5002/api/health", timeout=10)
    print("Health check:", out)
    
    rc, out, err = run("systemctl status homebaby 2>&1 | head -10", timeout=10)
    print("Status:", out)
else:
    print("Import failed, need to debug further...")
    # Check what's actually installed
    rc, out, err = run("pip show SQLAlchemy 2>&1", timeout=10)
    print("SQLAlchemy version:", out)

ssh.close()
