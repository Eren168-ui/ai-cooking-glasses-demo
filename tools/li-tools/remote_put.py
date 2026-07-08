import os
import sys

import paramiko


host = os.environ.get("GLASS_VM_HOST")
user = os.environ.get("GLASS_VM_USER")
password = os.environ.get("GLASS_VM_PASSWORD")

if not host or not user or not password or len(sys.argv) != 3:
    print("Usage: remote_put.py <local-path> <remote-path>", file=sys.stderr)
    print("Set GLASS_VM_HOST, GLASS_VM_USER, and GLASS_VM_PASSWORD before running.", file=sys.stderr)
    sys.exit(1)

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
sftp.put(sys.argv[1], sys.argv[2])
sftp.close()
ssh.close()
print(sys.argv[2])
