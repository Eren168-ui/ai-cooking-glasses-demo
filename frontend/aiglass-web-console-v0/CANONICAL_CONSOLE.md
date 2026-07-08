# Canonical Control Console

This is the canonical V1.6 visual control console.

- Run URL: `http://127.0.0.1:8791/`
- Page: `static/index.html`
- Title: `AI 眼镜视频真机测试台`
- Real backend target: `http://127.0.0.1:8790`

Do not create a replacement console for V1.6. Keep this dark 8791 page and integrate new status fields here.

Port roles:

- `8790`: real demo backend and glasses `agentd` endpoint.
- `8791`: visual test console for the user and acceptance testing.

The console must keep the AI-gated rule visible: timer is hint-only and must not advance steps without AI vision confirmation.
