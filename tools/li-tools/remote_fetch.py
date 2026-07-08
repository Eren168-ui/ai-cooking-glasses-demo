import os
import sys

import paramiko


host = os.environ.get("GLASS_VM_HOST")
user = os.environ.get("GLASS_VM_USER")
password = os.environ.get("GLASS_VM_PASSWORD")

if not host or not user or not password or len(sys.argv) != 3:
    print("Usage: remote_fetch.py <remote-path> <local-path>", file=sys.stderr)
    print("Set GLASS_VM_HOST, GLASS_VM_USER, and GLASS_VM_PASSWORD before running.", file=sys.stderr)
    sys.exit(1)

remote_path = sys.argv[1]
local_path = sys.argv[2]
os.makedirs(os.path.dirname(os.path.abspath(local_path)), exist_ok=True)

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(
    host,
    username=user,
    password=password,
    look_for_keys=False,
    allow_agent=False,
    timeout=15,
)
sftp = ssh.open_sftp()
sftp.get(remote_path, local_path)
sftp.close()
ssh.close()
print(local_path)
