import os
import sys

import paramiko


host = os.environ.get("GLASS_VM_HOST")
user = os.environ.get("GLASS_VM_USER")
password = os.environ.get("GLASS_VM_PASSWORD")

if not host or not user or not password:
    print("Set GLASS_VM_HOST, GLASS_VM_USER, and GLASS_VM_PASSWORD before running this script.", file=sys.stderr)
    sys.exit(1)

command = " ".join(sys.argv[1:])
if not command:
    print("Usage: remote_cmd.py <command>", file=sys.stderr)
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
stdin, stdout, stderr = ssh.exec_command(command)
out = stdout.read().decode("utf-8", errors="replace")
err = stderr.read().decode("utf-8", errors="replace")
code = stdout.channel.recv_exit_status()
if out:
    sys.stdout.buffer.write(out.encode("utf-8", errors="replace"))
if err:
    sys.stderr.buffer.write(err.encode("utf-8", errors="replace"))
ssh.close()
sys.exit(code)
