# Windows Quick Start

## 离线模式

```powershell
git clone <repo-url>
cd aiglass-web-console-v0
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python server.py --mode offline --port 8791
```

打开：

```text
http://127.0.0.1:8791/
```

也可以运行：

```powershell
.\scripts\start_windows.ps1
```

或：

```bat
scripts\start_offline_windows.bat
```

## 接真机后端

先启动原 `demo_backend`，保持端口 `8790`：

```powershell
python demo_backend\server.py --host 0.0.0.0 --port 8790
```

再启动本控制台：

```powershell
python server.py --mode proxy --target http://127.0.0.1:8790 --port 8791
```

打开：

```text
http://127.0.0.1:8791/
```

不要让眼镜 `agentd` 连接 `8791`。眼镜 `agentd` 应连接：

```text
ws://<Windows_IP>:8790/agent
```
