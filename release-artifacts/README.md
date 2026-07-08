# Release Artifacts

This review repository intentionally excludes large runtime artifacts, captured media, logs, zip archives, and build output.

Known artifacts that may be needed for a hardware release but are not collected here:

- Cross-compile toolchain under the VM `tools/linux/toolchain/...`.
- Previously built `launcher-app` binaries from the glasses device or VM build directory.
- Demo run evidence under `demo_runs/`, including captured frames and logs.
- Archived or backup control consoles.

The SDK static/shared libraries under `glasses/SDK/ai_glass_sdk/lib/` are retained because `glasses/src/launcher-app/Makefile` links against `libai_glass_sdk.a`. Reviewers should confirm license and redistribution policy before publishing a public repository.
