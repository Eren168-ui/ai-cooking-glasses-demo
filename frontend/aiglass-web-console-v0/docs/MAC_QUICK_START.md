# Mac Quick Start

## Offline 模式

```bash
cd aiglass-web-console-v0
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python server.py --mode offline --port 8791
```

打开：

```text
http://127.0.0.1:8791/
```

## Replay 模式

```bash
python server.py --mode replay --port 8791
```

页面中可以加载内置样例图，也可以上传本地图片。Replay 图片不是眼镜真机拍摄证据。

## Proxy 模式

```bash
python server.py --mode proxy --target http://127.0.0.1:8790 --port 8791
```

注意：`8790` 必须留给真实眼镜后端，本控制台默认使用 `8791`。
