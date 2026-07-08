import os
import posixpath
import sys
import time

import paramiko


HOST = os.environ.get("GLASS_VM_HOST")
USER = os.environ.get("GLASS_VM_USER")
PASSWORD = os.environ.get("GLASS_VM_PASSWORD")
SDK_DIR = os.environ.get("GLASS_SDK_DIR")


def die(message):
    print(message, file=sys.stderr)
    sys.exit(1)


def run(ssh, command, timeout=None):
    stdin, stdout, stderr = ssh.exec_command(command, timeout=timeout, get_pty=False)
    out = stdout.read().decode("utf-8", errors="replace")
    err = stderr.read().decode("utf-8", errors="replace")
    code = stdout.channel.recv_exit_status()
    return code, out, err


def shell_quote(value):
    return "'" + value.replace("'", "'\"'\"'") + "'"


def main():
    if not HOST or not USER or not PASSWORD or not SDK_DIR:
        die("Set GLASS_VM_HOST, GLASS_VM_USER, GLASS_VM_PASSWORD, and GLASS_SDK_DIR before running this script.")

    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(
        HOST,
        username=USER,
        password=PASSWORD,
        look_for_keys=False,
        allow_agent=False,
        timeout=15,
    )

    code, sdk_abs, err = run(ssh, f"cd {shell_quote(SDK_DIR)} && pwd")
    if code != 0:
        die(err or "SDK directory not found")
    sdk_abs = sdk_abs.strip()
    examples_dir = posixpath.join(sdk_abs, "examples")

    bootstrap = (
        "bash -lc '"
        "source ~/.bashrc >/dev/null 2>&1 || true; "
        "which arm-rockchip831-linux-uclibcgnueabihf-gcc; "
        "arm-rockchip831-linux-uclibcgnueabihf-gcc -dumpmachine; "
        "arm-rockchip831-linux-uclibcgnueabihf-gcc --version | head -1"
        "'"
    )
    code, out, err = run(ssh, bootstrap)
    print("== toolchain ==")
    print(out.strip())
    if code != 0:
        die(err or "cross compiler not available")

    list_cmd = (
        f"find {shell_quote(examples_dir)} -mindepth 1 -maxdepth 1 -type d "
        "-printf '%f\n' | sort"
    )
    code, out, err = run(ssh, list_cmd)
    if code != 0:
        die(err or "failed to list examples")

    names = [
        line.strip()
        for line in out.splitlines()
        if line.strip() and line.strip() != "build" and not line.strip().startswith("_")
    ]
    print("== examples ==")
    print("\n".join(names))

    build_jobs = []
    for name in names:
        example_dir = posixpath.join(examples_dir, name)
        code, _, _ = run(ssh, f"test -f {shell_quote(posixpath.join(example_dir, 'Makefile'))}")
        if code == 0:
            build_jobs.append((name, example_dir, "top-level example"))
            continue
        nested_cmd = (
            f"find {shell_quote(example_dir)} -path '*/glasses/Makefile' "
            "-printf '%h\n' | sort"
        )
        nested_code, nested_out, _ = run(ssh, nested_cmd)
        nested_dirs = [line.strip() for line in nested_out.splitlines() if line.strip()]
        if nested_code == 0 and nested_dirs:
            for nested_dir in nested_dirs:
                rel_name = nested_dir.replace(examples_dir + "/", "")
                build_jobs.append((rel_name.replace("/", "_"), nested_dir, "nested glasses example"))
        else:
            build_jobs.append((name, example_dir, "no Makefile"))

    results = []
    log_dir = posixpath.join(examples_dir, "_build_logs")
    run(ssh, f"mkdir -p {shell_quote(log_dir)}")

    for name, example_dir, kind in build_jobs:
        log_path = posixpath.join(log_dir, f"{name}.log")
        print(f"\n== build {name} ==")
        if kind == "no Makefile":
            print(f"SKIP {name}: no Makefile found")
            results.append((name, "SKIP", "no Makefile found", log_path))
            continue
        start = time.time()
        cmd = (
            "bash -lc "
            + shell_quote(
                "source ~/.bashrc >/dev/null 2>&1 || true; "
                f"cd {shell_quote(example_dir)} && "
                "(make clean >/dev/null 2>&1 || true) && "
                f"make V=1 > {shell_quote(log_path)} 2>&1"
            )
        )
        code, out, err = run(ssh, cmd, timeout=120)
        status = "PASS" if code == 0 else "FAIL"
        duration = round(time.time() - start, 1)
        tail_code, tail, _ = run(ssh, f"tail -40 {shell_quote(log_path)}")
        print(f"{status} {name} ({duration}s)")
        if code != 0:
            print(tail.strip())
        results.append((name, status, kind, log_path))

    print("\n== built files ==")
    code, out, err = run(
        ssh,
        f"find {shell_quote(posixpath.join(examples_dir, 'build'))} -maxdepth 1 -type f "
        "-exec file {} \\; 2>/dev/null | sort",
    )
    print(out.strip() or err.strip())

    report_lines = [
        "# SDK examples build report",
        "",
        f"- SDK: `{sdk_abs}`",
        f"- Host: `{HOST}`",
        "",
        "| example | result | note | log |",
        "|---|---:|---|---|",
    ]
    for name, status, note, log_path in results:
        report_lines.append(f"| {name} | {status} | {note} | `{log_path}` |")
    report = "\n".join(report_lines) + "\n"
    report_path = posixpath.join(examples_dir, "SDK_EXAMPLES_BUILD_REPORT.md")
    sftp = ssh.open_sftp()
    with sftp.file(report_path, "w") as fh:
        fh.write(report)
    sftp.close()
    print(f"\nreport: {report_path}")
    ssh.close()


if __name__ == "__main__":
    main()
