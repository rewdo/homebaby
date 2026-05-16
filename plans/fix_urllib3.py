"""Fix: pin urllib3 for OpenSSL 1.0.2 compatibility on CentOS 7"""
import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('8.140.253.161', 22, 'root', 'Br13j,hhrh6!', look_for_keys=False, allow_agent=False)

def run(cmd, timeout=30):
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    rc = stdout.channel.recv_exit_status()
    out = stdout.read().decode('utf-8', errors='replace')
    err = stderr.read().decode('utf-8', errors='replace')
    return rc, out, err

# Pin urllib3
print("Pin urllib3 to v1.x...")
rc, out, err = run(
    ". /var/www/homebaby/venv/bin/activate && "
    "pip install 'urllib3<2' 2>&1 | tail -5", timeout=60)
print(out[-300:])

# Test import
print("Test import...")
rc, out, err = run(
    "cd /var/www/homebaby && . venv/bin/activate && "
    "python3 -c 'from app import app; print(\"IMPORT OK\")' 2>&1", timeout=15)
print(out)
if "IMPORT OK" in out:
    print("Import successful!")
    print("Restarting service...")
    run("systemctl restart homebaby", timeout=10)
    import time
    time.sleep(3)
    rc, out, err = run("curl -s http://127.0.0.1:5002/api/health", timeout=10)
    print("Health:", out)
    rc, out, err = run("systemctl status homebaby 2>&1 | head -8", timeout=10)
    print("Status:", out)
else:
    print("Still failing!")

ssh.close()
