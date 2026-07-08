import argparse
import asyncio
import json
import sys

import websockets


async def handler(websocket):
    print("SERVER_CLIENT_CONNECTED", flush=True)

    async def receiver():
        async for message in websocket:
            print(f"FROM_AGENT {message}", flush=True)

    recv_task = asyncio.create_task(receiver())
    try:
        for raw in COMMANDS:
            await websocket.send(raw)
            print(f"TO_AGENT {raw}", flush=True)
            await asyncio.sleep(args.delay)

        if args.stdin:
            loop = asyncio.get_running_loop()
            while True:
                line = await loop.run_in_executor(None, sys.stdin.readline)
                if not line:
                    break
                line = line.strip()
                if not line:
                    continue
                await websocket.send(line)
                print(f"TO_AGENT {line}", flush=True)

        await asyncio.sleep(args.wait)
    finally:
        recv_task.cancel()


def command_json(name: str) -> str:
    upper = name.upper()
    if upper in {"PING", "STATUS", "CAPTURE", "WAIT_BUTTON", "RUN_DEMO"}:
        return json.dumps({"type": upper}, ensure_ascii=False)
    if upper.startswith("SPEAK:"):
        return json.dumps({"type": "SPEAK", "text": name.split(":", 1)[1]}, ensure_ascii=False)
    if upper.startswith("DISPLAY:"):
        return json.dumps({"type": "DISPLAY", "text": name.split(":", 1)[1]}, ensure_ascii=False)
    return name


parser = argparse.ArgumentParser()
parser.add_argument("--host", default="0.0.0.0")
parser.add_argument("--port", type=int, default=8787)
parser.add_argument("--command", action="append", default=[])
parser.add_argument("--stdin", action="store_true")
parser.add_argument("--delay", type=float, default=1.0)
parser.add_argument("--wait", type=float, default=60.0)
args = parser.parse_args()
COMMANDS = [command_json(c) for c in args.command]


async def main():
    async with websockets.serve(handler, args.host, args.port):
        print(f"SERVER_LISTENING ws://{args.host}:{args.port}/agent", flush=True)
        await asyncio.Future()


asyncio.run(main())
