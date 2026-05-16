"""Quick fix: upload updated file to server"""
import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('8.140.253.161', 22, 'root', 'Br13j,hhrh6!', look_for_keys=False, allow_agent=False)
sftp = ssh.open_sftp()

sftp.put(
    r'D:\coding\quanzhan\homebaby\backend\templates\admin\dashboard.html',
    '/var/www/homebaby/admin/dashboard.html'
)
sftp.close()

stdin, stdout, stderr = ssh.exec_command('systemctl restart homebaby', timeout=10)
stdout.channel.recv_exit_status()
ssh.close()
print("Updated and restarted!")
