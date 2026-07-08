# Security Review

## Summary

Sensitive information was scanned during repository collection. One real DashScope API key was found in `backend/demo_backend/start_with_api.bat` and replaced with an environment-variable check. The real key value is intentionally not repeated here.

## Findings

| Item | Status | Notes |
| -- | -- | -- |
| Real API key in startup script | Removed | `backend/demo_backend/start_with_api.bat` now requires `DASHSCOPE_API_KEY` from the shell |
| `.env` files | Not committed | `.env.example` is provided |
| VM password | Not committed | Helper scripts read `GLASS_VM_PASSWORD` from environment |
| Private keys / `.pem` / `id_rsa` | Not found in collected files | Also covered by `.gitignore` |
| SDK binary strings | Review needed | Binary `.a/.so` contain generic strings such as `Bearer`, `Cookie`, etc.; no project secret was identified |

## Required Server Configuration

- `DASHSCOPE_API_KEY`
- `DASHSCOPE_BASE_URL`
- `DASHSCOPE_VISION_MODEL`
- Any deployment-specific host/port configuration
- Device/VM credentials must be injected outside git

## Before Public GitHub

- Confirm whether SDK `.a/.so` can be redistributed.
- Re-run secret scanning with a dedicated tool such as Gitleaks.
- Review all historical docs under `docs/source-li-*` for stale local paths and personal machine names.
